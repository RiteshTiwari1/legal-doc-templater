/**
 * API client for backend communication.
 * Created by UOIONHHC
 */
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 120000, // 120 seconds timeout for file uploads (Gemini can be slow)
});

// Add request interceptor to handle FormData (don't set Content-Type for FormData)
api.interceptors.request.use((config) => {
  if (config.data instanceof FormData) {
    // Remove Content-Type header for FormData - let browser set it with boundary
    delete config.headers['Content-Type'];
  }
  return config;
});

// Add response interceptor for debugging
api.interceptors.response.use(
  (response) => {
    console.log('API Response received:', {
      url: response.config.url,
      status: response.status,
      dataSize: JSON.stringify(response.data).length,
    });
    return response;
  },
  (error) => {
    console.error('API Error:', {
      url: error.config?.url,
      message: error.message,
      code: error.code,
      status: error.response?.status,
      data: error.response?.data,
    });
    return Promise.reject(error);
  }
);

// Types
export interface VariableDefinition {
  key: string;
  label: string;
  description?: string;
  example?: string;
  required: boolean;
  dtype?: string;
  regex?: string;
  enum_values?: string[];
}

export interface UploadResponse {
  document_id: number;
  extracted_text: string;
  detected_variables: VariableDefinition[];
  similarity_tags: string[];
  preview_template: string;
}

export interface TemplateCreate {
  title: string;
  file_description?: string;
  jurisdiction?: string;
  doc_type?: string;
  body_md: string;
  variables: VariableDefinition[];
  similarity_tags?: string[];
}

export interface TemplateMatch {
  template_id: string;
  title: string;
  score: number;
  justification: string;
  preview: string;
}

export interface TemplateListItem {
  id: string;
  title: string;
  doc_type?: string;
  jurisdiction?: string;
  variable_count: number;
  created_at: string;
}

export interface TemplateResponse {
  id: string;
  title: string;
  file_description?: string;
  jurisdiction?: string;
  doc_type?: string;
  body_md: string;
  similarity_tags?: string[];
  variables: VariableDefinition[];
  created_at: string;
}

export interface InstanceListItem {
  id: number;
  template_id: string;
  template_title: string;
  user_query: string;
  created_at: string;
  preview: string;
}

export interface InstanceDetail {
  id: number;
  template_id: string;
  template_title: string;
  user_query: string;
  answers_json: Record<string, any>;
  draft_md: string;
  status: string;
  created_at: string;
}

export interface WebSearchResult {
  url: string;
  title: string;
  snippet: string;
  score: number;
}

export interface DraftMatchResponse {
  matches: TemplateMatch[];
  alternatives: TemplateMatch[];
  web_results?: WebSearchResult[];
}

export interface QuestionItem {
  variable_key: string;
  question: string;
  example?: string;
  required: boolean;
}

export interface QuestionsResponse {
  prefilled: Record<string, any>;
  questions: QuestionItem[];
}

export interface DraftResponse {
  instance_id: number;
  draft_md: string;
  template_id: string;
}

// API functions
export const uploadDocument = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);
  
  // Don't set Content-Type - axios will set it automatically with boundary for FormData
  // Use longer timeout for uploads (Gemini processing can take 60+ seconds)
  const response = await api.post<UploadResponse>('/upload', formData, {
    timeout: 180000, // 180 seconds (3 minutes) for large file processing
    headers: {
      // Don't set Content-Type - browser will set it with boundary
    },
  });
  
  return response.data;
};

export const createTemplate = async (template: TemplateCreate) => {
  const response = await api.post('/templates', template);
  return response.data;
};

export const listTemplates = async () => {
  const response = await api.get('/templates');
  return response.data;
};

export const getTemplate = async (templateId: string) => {
  const response = await api.get(`/templates/${templateId}`);
  return response.data;
};

export const matchTemplates = async (query: string): Promise<DraftMatchResponse> => {
  const response = await api.post<DraftMatchResponse>('/drafts/match', { query });
  return response.data;
};

export const getQuestions = async (templateId: string, userQuery: string): Promise<QuestionsResponse> => {
  const response = await api.post<QuestionsResponse>('/drafts/questions', { query: userQuery }, {
    params: { template_id: templateId },
  });
  return response.data;
};

export const generateDraft = async (
  templateId: string,
  userQuery: string,
  answers: Record<string, any>
): Promise<DraftResponse> => {
  const response = await api.post<DraftResponse>('/drafts/generate', {
    template_id: templateId,
    user_query: userQuery,
    answers,
  });
  return response.data;
};

export const getDraftHistory = async () => {
  const response = await api.get('/drafts/history');
  return response.data;
};

export const getDraftDetail = async (instanceId: number) => {
  const response = await api.get(`/drafts/history/${instanceId}`);
  return response.data;
};

export const processWebDocument = async (url: string, userQuery: string) => {
  const response = await api.post('/drafts/process-web-document', null, {
    params: { url, user_query: userQuery },
  });
  return response.data;
};

