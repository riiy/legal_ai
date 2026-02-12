export interface AdminStats {
    users: {
        total: number;
        new_week: number;
        new_month: number;
    };
    lawyers: {
        total: number;
        verified: number;
        unverified: number;
        new_week: number;
        new_month: number;
    };
    cases: {
        total: number;
        draft: number;
        analyzed: number;
        completed: number;
        new_week: number;
        new_month: number;
    };
    points: {
        total_issued: number;
        total_spent: number;
        circulating: number;
    };
}

export interface AdminSetting {
    key: string;
    value: any;
    type: 'int' | 'float' | 'string' | 'bool';
    description?: string;
}

export interface AdminSettingLog {
    id: string;
    key: string;
    old_value: string;
    new_value: string;
    admin_id: string;
    created_at: string;
}
