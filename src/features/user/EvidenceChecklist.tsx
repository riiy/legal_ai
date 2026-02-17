import React, { useState, useEffect } from 'react';
import {
  DndContext,
  closestCenter,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  DragEndEvent,
  useDroppable,
} from '@dnd-kit/core';
import {
  SortableContext,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
  useSortable,
} from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { Card } from '../../components/ui/card';
import { CheckCircle2, Circle, GripVertical } from 'lucide-react';
import { cn } from '../../components/ui/utils';

interface EvidenceItem {
  item: string;
  status: 'available' | 'missing';
}

interface EvidenceChecklistProps {
  items: EvidenceItem[];
  onUpdate: (items: EvidenceItem[]) => void;
}

interface SortableItemProps {
  id: string;
  item: string;
  status: 'available' | 'missing';
}

function SortableItem({ id, item, status }: SortableItemProps) {
  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id });

  const style = {
    transform: CSS.Translate.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
    zIndex: isDragging ? 50 : 'auto',
  };

  return (
    <div
      ref={setNodeRef}
      style={style}
      className={cn(
        'flex items-center gap-3 p-3 mb-2 bg-white rounded-lg border shadow-sm group',
        status === 'available'
          ? 'border-green-100 bg-green-50/30'
          : 'border-slate-200',
      )}
    >
      <div
        {...attributes}
        {...listeners}
        className="cursor-grab active:cursor-grabbing text-slate-400 p-1 -ml-1"
      >
        <GripVertical className="w-4 h-4" />
      </div>
      <div className="flex-1 flex items-center gap-2 overflow-hidden">
        {status === 'available' ? (
          <CheckCircle2 className="w-4 h-4 text-green-600 flex-shrink-0" />
        ) : (
          <Circle className="w-4 h-4 text-slate-300 flex-shrink-0" />
        )}
        <span
          className={cn(
            'text-sm font-medium truncate',
            status === 'available' ? 'text-green-900' : 'text-slate-700',
          )}
        >
          {item}
        </span>
      </div>
    </div>
  );
}

function DroppableZone({
  id,
  children,
  className,
}: {
  id: string;
  children: React.ReactNode;
  className?: string;
}) {
  const { setNodeRef, isOver } = useDroppable({ id });

  return (
    <div
      ref={setNodeRef}
      className={cn(
        className,
        isOver &&
          'ring-2 ring-blue-400 ring-inset bg-blue-50/30 transition-all',
      )}
    >
      {children}
    </div>
  );
}

export function EvidenceChecklist({
  items: initialItems,
  onUpdate,
}: EvidenceChecklistProps) {
  const [items, setItems] = useState<EvidenceItem[]>(initialItems);

  useEffect(() => {
    setItems(initialItems);
  }, [initialItems]);

  const sensors = useSensors(
    useSensor(PointerSensor, {
      activationConstraint: {
        distance: 5,
      },
    }),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    }),
  );

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;

    if (!over) return;

    const activeId = active.id as string;
    const overId = over.id as string;

    const activeItem = items.find(i => i.item === activeId);
    if (!activeItem) return;

    const overItem = items.find(i => i.item === overId);
    let newStatus = activeItem.status;

    // Check if dropped over a container or an item in a container
    if (
      overId === 'available-zone' ||
      (overItem && overItem.status === 'available')
    ) {
      newStatus = 'available';
    } else if (
      overId === 'missing-zone' ||
      (overItem && overItem.status === 'missing')
    ) {
      newStatus = 'missing';
    }

    if (newStatus !== activeItem.status) {
      const newItems = items.map(item => {
        if (item.item === activeId) {
          return { ...item, status: newStatus };
        }
        return item;
      });

      setItems(newItems);
      onUpdate(newItems);
    }
  };

  const availableItems = items.filter(i => i.status === 'available');
  const missingItems = items.filter(i => i.status === 'missing');

  return (
    <div className="flex flex-col gap-6 w-full max-w-4xl mx-auto p-4">
      <div className="text-center space-y-1">
        <h2 className="text-xl font-bold text-slate-900">核对您的证据</h2>
        <p className="text-sm text-slate-500">
          拖拽项目到对应区域，帮助我们更好地分析您的案件
        </p>
      </div>

      <DndContext
        sensors={sensors}
        collisionDetection={closestCenter}
        onDragEnd={handleDragEnd}
      >
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Available Zone */}
          <div className="flex flex-col gap-4">
            <div className="flex items-center justify-between px-2">
              <h3 className="text-sm font-bold text-slate-600 uppercase tracking-wider">
                已备证据
              </h3>
              <span className="bg-green-100 text-green-700 text-xs font-bold px-2 py-1 rounded-full">
                {availableItems.length}
              </span>
            </div>
            <DroppableZone id="available-zone">
              <Card className="p-4 bg-slate-50/50 min-h-[300px] border-dashed border-2 border-slate-200 transition-colors hover:bg-slate-50">
                <SortableContext
                  items={availableItems.map(i => i.item)}
                  strategy={verticalListSortingStrategy}
                >
                  <div className="space-y-2 h-full">
                    {availableItems.length > 0 ? (
                      availableItems.map(i => (
                        <SortableItem
                          key={i.item}
                          id={i.item}
                          item={i.item}
                          status={i.status}
                        />
                      ))
                    ) : (
                      <div className="h-[200px] flex flex-col items-center justify-center text-slate-400 text-sm text-center px-4 pointer-events-none">
                        <CheckCircle2 className="w-8 h-8 mb-2 opacity-20" />
                        <p>拖拽已有的证据到此处</p>
                      </div>
                    )}
                  </div>
                </SortableContext>
              </Card>
            </DroppableZone>
          </div>

          {/* Missing Zone */}
          <div className="flex flex-col gap-4">
            <div className="flex items-center justify-between px-2">
              <h3 className="text-sm font-bold text-slate-600 uppercase tracking-wider">
                待备证据
              </h3>
              <span className="bg-slate-200 text-slate-600 text-xs font-bold px-2 py-1 rounded-full">
                {missingItems.length}
              </span>
            </div>
            <DroppableZone id="missing-zone">
              <Card className="p-4 bg-slate-50/50 min-h-[300px] border-dashed border-2 border-slate-200 transition-colors hover:bg-slate-50">
                <SortableContext
                  items={missingItems.map(i => i.item)}
                  strategy={verticalListSortingStrategy}
                >
                  <div className="space-y-2 h-full">
                    {missingItems.length > 0 ? (
                      missingItems.map(i => (
                        <SortableItem
                          key={i.item}
                          id={i.item}
                          item={i.item}
                          status={i.status}
                        />
                      ))
                    ) : (
                      <div className="h-[200px] flex flex-col items-center justify-center text-slate-400 text-sm text-center px-4 pointer-events-none">
                        <Circle className="w-8 h-8 mb-2 opacity-20" />
                        <p>所有推荐证据均已准备</p>
                      </div>
                    )}
                  </div>
                </SortableContext>
              </Card>
            </DroppableZone>
          </div>
        </div>
      </DndContext>
    </div>
  );
}
