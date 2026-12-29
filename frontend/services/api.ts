
import { 
  PaginatedResponse, 
  ProfileDetail, 
  Project, 
  BlogPost, 
  BlogCategory,
  WorkExperience, 
  Education, 
  Certificate, 
  Achievement, 
  Testimonial, 
  Skill,
  Image
} from '../types';

export interface PortfolioDataResponse {
  profile: ProfileDetail | null;
  projects: Project[];
  featuredProjects: Project[];
  blogPosts: BlogPost[];
  experience: WorkExperience[];
  education: Education[];
  certificates: Certificate[];
  achievements: Achievement[];
  testimonials: Testimonial[];
  skills: Skill[];
  images: Image[];
}

// Use Vite environment variables when available (set in `.env.local`).
// - VITE_API_URL (e.g. http://127.0.0.1:8000)
// - VITE_API_BASE_PATH (e.g. /api)
// Fallback to sensible defaults when variables are not provided.
const API_URL = (import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000').replace(/\/+$/,'');
const API_BASE_PATH = (import.meta.env.VITE_API_BASE_PATH ?? '/api').replace(/^\/?/, '/').replace(/\/+$/,'');
const API_BASE_URL = `${API_URL}${API_BASE_PATH}`;

const inFlightRequests = new Map<string, Promise<any>>();
const shortCache = new Map<string, { data: any; expiry: number }>();

async function fetchJson<T>(endpoint: string, params: Record<string, any> = {}): Promise<T> {
  const url = new URL(`${API_BASE_URL}${endpoint}`);
  Object.keys(params).forEach(key => {
    if (params[key] !== undefined && params[key] !== null) {
      url.searchParams.append(key, String(params[key]));
    }
  });

  const cacheKey = url.toString();
  const now = Date.now();

  const cached = shortCache.get(cacheKey);
  if (cached && cached.expiry > now) {
    return cached.data as T;
  }

  if (inFlightRequests.has(cacheKey)) {
    return inFlightRequests.get(cacheKey)!;
  }

  const fetchPromise = (async () => {
    try {
      const response = await fetch(cacheKey);
      if (!response.ok) {
        throw new Error(`API Error: ${response.statusText}`);
      }
      const data = await response.json();
      shortCache.set(cacheKey, { data, expiry: Date.now() + 3000 });
      return data as T;
    } finally {
      inFlightRequests.delete(cacheKey);
    }
  })();

  inFlightRequests.set(cacheKey, fetchPromise);
  return fetchPromise;
}

export const api = {
  getPortfolioData: () => fetchJson<PortfolioDataResponse>('/portfolio-data/'),
  getProfiles: () => fetchJson<PaginatedResponse<{id: number}>>('/profiles/'),
  getProfileDetail: (id: number) => fetchJson<ProfileDetail>(`/profiles/${id}/`),
  
  getProjects: (params: { featured?: boolean; page?: number; show_on_home?: boolean; search?: string; status?: string; limit?: number } = {}) => 
    fetchJson<PaginatedResponse<Project>>('/projects/', { 
      is_featured: params.featured ? 'true' : undefined, 
      show_on_home: params.show_on_home ? 'true' : undefined, 
      search: params.search,
      status: params.status,
      limit: params.limit || undefined,
      offset: params.page ? (params.page - 1) * (params.limit || 15) : undefined
    }),
  getProjectDetail: (slug: string) => fetchJson<Project>(`/projects/${slug}/`),

  getBlogPosts: (params: { featured?: boolean; page?: number; show_on_home?: boolean; search?: string; category?: string; tags?: string; limit?: number } = {}) => 
    fetchJson<PaginatedResponse<BlogPost>>('/blog/', { 
      is_featured: params.featured ? 'true' : undefined, 
      show_on_home: params.show_on_home ? 'true' : undefined,
      search: params.search,
      category: params.category,
      tags: params.tags,
      limit: params.limit || undefined,
      offset: params.page ? (params.page - 1) * (params.limit || 15) : undefined
    }),
  getBlogPostDetail: (slug: string) => fetchJson<BlogPost>(`/blog/${slug}/`),
  getBlogCategories: () => fetchJson<PaginatedResponse<BlogCategory>>('/blog/categories/'),

  getExperience: (params: { show_on_home?: boolean; page?: number; limit?: number } = {}) => fetchJson<PaginatedResponse<WorkExperience>>('/work-experience/', { show_on_home: params.show_on_home ? 'true' : undefined, ordering: '-start_date', limit: params.limit || undefined, offset: params.page ? (params.page - 1) * (params.limit || 10) : undefined }),
  getExperienceDetail: (id: number) => fetchJson<WorkExperience>(`/work-experience/${id}/`),

  getEducation: (params: { show_on_home?: boolean; page?: number; limit?: number } = {}) => fetchJson<PaginatedResponse<Education>>('/education/', { show_on_home: params.show_on_home ? 'true' : undefined, ordering: '-start_date', limit: params.limit || undefined, offset: params.page ? (params.page - 1) * (params.limit || 10) : undefined }),
  getEducationDetail: (slug: string) => fetchJson<Education>(`/education/${slug}/`),

  getCertificates: (params: { show_on_home?: boolean; page?: number; limit?: number } = {}) => fetchJson<PaginatedResponse<Certificate>>('/certificates/', { show_on_home: params.show_on_home ? 'true' : undefined, ordering: '-issue_date', limit: params.limit || undefined, offset: params.page ? (params.page - 1) * (params.limit || 10) : undefined }),
  getCertificateDetail: (slug: string) => fetchJson<Certificate>(`/certificates/${slug}/`),

  getAchievements: (params: { show_on_home?: boolean; page?: number; limit?: number } = {}) => fetchJson<PaginatedResponse<Achievement>>('/achievements/', { show_on_home: params.show_on_home ? 'true' : undefined, ordering: '-date', limit: params.limit || undefined, offset: params.page ? (params.page - 1) * (params.limit || 10) : undefined }),
  getAchievementDetail: (slug: string) => fetchJson<Achievement>(`/achievements/${slug}/`),

  getTestimonials: (params: { featured?: boolean; show_on_home?: boolean; page?: number; limit?: number } = {}) => fetchJson<PaginatedResponse<Testimonial>>('/testimonials/', { is_featured: (params.featured ?? true) ? 'true' : undefined, show_on_home: params.show_on_home ? 'true' : undefined, limit: params.limit || undefined, offset: params.page ? (params.page - 1) * (params.limit || 10) : undefined }),
  getTestimonialDetail: (slug: string) => fetchJson<Testimonial>(`/testimonials/${slug}/`),

  getImages: (params: { show_on_home?: boolean; image_type?: string; limit?: number } = {}) => 
    fetchJson<PaginatedResponse<Image>>('/images/', { 
      show_on_home: params.show_on_home ? 'true' : undefined,
      image_type: params.image_type,
      limit: params.limit || 100
    }),
  
  // Fetch all skills - get all pages in single call
  getSkills: async (params: { show_on_home?: boolean; page?: number; limit?: number } = {}) => {
    // If specific page requested or show_on_home filter, use pagination
    if (params.page || params.show_on_home) {
      return fetchJson<PaginatedResponse<Skill>>('/skills/', { show_on_home: params.show_on_home ? 'true' : undefined, limit: params.limit || undefined, offset: params.page ? (params.page - 1) * (params.limit || 10) : undefined });
    }
    // Otherwise fetch all skills without pagination limit
    return fetchJson<PaginatedResponse<Skill>>('/skills/', { limit: 1000 });
  },
  getSkillDetail: (slug: string) => fetchJson<Skill>(`/skills/${slug}/`),

  sendContact: async (data: { name: string; email: string; subject: string; message: string; phone?: string }) => {
    const response = await fetch(`${API_BASE_URL}/contact/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to send message');
    return response.json();
  }
};
