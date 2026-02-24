/**
 * API 配置模块
 * 统一管理 API 基础 URL 和通用请求配置
 */

export const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

/**
 * 获取认证请求头
 */
export const getAuthHeaders = (accessToken: string) => ({
    'Authorization': `Bearer ${accessToken}`,
    'Content-Type': 'application/json',
});

/**
 * 构建 API 路径
 */
export const apiUrl = (path: string) => `${API_BASE}${path}`;
