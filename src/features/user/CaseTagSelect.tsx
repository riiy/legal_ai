import { useState, useEffect } from 'react';
import { Check, ChevronsUpDown, X } from 'lucide-react';
import { cn } from '../../components/ui/utils';
import { Button } from '../../components/ui/button';
import {
  Command,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
} from '../../components/ui/command';
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '../../components/ui/popover';
import { Badge } from '../../components/ui/badge';


interface Tag {
  name: string;
  children?: Tag[];
}

interface FlattenedTag {
  label: string;
  value: string;
}

interface CaseTagSelectProps {
  value: string[];
  onChange: (value: string[]) => void;
  className?: string;
}

export function CaseTagSelect({ value, onChange, className }: CaseTagSelectProps) {
  const [open, setOpen] = useState(false);
  const [tags, setTags] = useState<FlattenedTag[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchTags() {
      try {
        const response = await fetch('/api/meta/case-tags');
        if (response.ok) {
          const data: Tag[] = await response.json();
          setTags(flattenTags(data));
        }
      } catch (error) {
        console.error('Failed to fetch case tags:', error);
      } finally {
        setLoading(false);
      }
    }

    fetchTags();
  }, []);

  const flattenTags = (nodes: Tag[], path: string[] = []): FlattenedTag[] => {
    let result: FlattenedTag[] = [];
    nodes.forEach((node) => {
      const currentPath = [...path, node.name];
      if (!node.children || node.children.length === 0) {
        result.push({
          label: currentPath.join(' > '),
          value: node.name,
        });
      } else {
        result = [...result, ...flattenTags(node.children, currentPath)];
      }
    });
    return result;
  };

  const toggleTag = (tagValue: string) => {
    const newValue = value.includes(tagValue)
      ? value.filter((v) => v !== tagValue)
      : [...value, tagValue];
    onChange(newValue);
  };

  const removeTag = (tagValue: string) => {
    onChange(value.filter((v) => v !== tagValue));
  };

  return (
    <div className={cn('flex flex-col gap-2', className)}>
      <Popover open={open} onOpenChange={setOpen}>
        <PopoverTrigger asChild>
          <Button
            variant="outline"
            role="combobox"
            aria-expanded={open}
            className="w-full justify-between"
          >
            <span className="truncate">
              {value.length > 0 ? `已选择 ${value.length} 个领域` : '选择专业领域...'}
            </span>
            <ChevronsUpDown className="ml-2 h-4 w-4 shrink-0 opacity-50" />
          </Button>
        </PopoverTrigger>
        <PopoverContent className="w-[var(--radix-popover-trigger-width)] p-0" align="start">
          <Command className="rounded-lg border shadow-md bg-white" filter={(value: string, search: string) => {
            if (value.toLowerCase().includes(search.toLowerCase())) return 1;
            return 0;
          }}>
            <CommandInput placeholder="搜索案由..." />
            <CommandList>
              <CommandEmpty>{loading ? '加载中...' : '未找到相关案由'}</CommandEmpty>
              <CommandGroup className="max-h-[300px] overflow-auto">
                {tags.map((tag) => (
                  <CommandItem
                    key={tag.label}
                    value={tag.label}
                    onSelect={() => toggleTag(tag.value)}
                  >
                    <Check
                      className={cn(
                        'mr-2 h-4 w-4',
                        value.includes(tag.value) ? 'opacity-100' : 'opacity-0'
                      )}
                    />
                    {tag.label}
                  </CommandItem>
                ))}
              </CommandGroup>
            </CommandList>
          </Command>
        </PopoverContent>
      </Popover>

      {value.length > 0 && (
        <div className="flex flex-wrap gap-1">
          {value.map((v) => (
            <Badge key={v} variant="secondary" className="flex items-center gap-1">
              {v}
              <X
                className="h-3 w-3 cursor-pointer hover:text-destructive"
                onClick={() => removeTag(v)}
              />
            </Badge>
          ))}
        </div>
      )}
    </div>
  );
}
