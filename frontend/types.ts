
export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface Image {
  id: number;
  image_url: string | null;
  alt_text: string;
  caption?: string;
  show_on_home?: boolean;
  image_type: string;
  linked_object_type: string | null;
}

export interface SocialLink {
  id: number;
  platform: string;
  url: string;
  icon?: string;
  show_on_home?: boolean;
}

export interface Skill {
  id: number;
  name: string;
  slug: string;
  skill_type: string;
  proficiency: string;
  icon?: string;
  description?: string;
  show_on_home?: boolean;
}

export interface ProfileDetail {
  id: number;
  full_name: string;
  headline: string;
  bio: string;
  profile_image: string | null;
  email: string;
  phone: string;
  location: string;
  years_of_experience: number;
  current_role: string;
  current_company: string;
  available_for_hire: boolean;
  resume_url: string | null;
  social_links: SocialLink[];
  skills: Skill[];
  images: Image[];
}

export interface Project {
  id: number;
  title: string;
  slug: string;
  short_description: string;
  description?: string;
  featured_image: string | null;
  featured_image_alt: string;
  live_url?: string;
  github_url?: string;
  demo_url?: string;
  technologies: string;
  status: 'in-progress' | 'completed' | 'on-hold' | 'archived';
  is_featured: boolean;
  show_on_home?: boolean;
  start_date?: string;
  end_date?: string;
  images?: Image[];
  updated_at?: string;
  // SEO Fields
  meta_title?: string;
  meta_description?: string;
  meta_keywords?: string;
  canonical_url?: string;
  // Open Graph / Social
  og_title?: string;
  og_description?: string;
  og_image?: string;
}

export interface BlogCategory {
  id: number;
  name: string;
  slug: string;
  description?: string;
  order: number;
  post_count: number;
  show_on_home: boolean;
}

export interface BlogPost {
  id: number;
  title: string;
  slug: string;
  excerpt: string;
  content: string;
  featured_image: string | null;
  featured_image_alt?: string;
  images?: Image[];
  published_at: string | null;
  reading_time: number;
  category: { name: string; slug: string; show_on_home?: boolean } | null;
  tags: { name: string; slug: string; show_on_home?: boolean }[];
  author: string | { id: number; name: string } | null;
  show_on_home?: boolean;
  // SEO Fields
  meta_title?: string;
  meta_description?: string;
  meta_keywords?: string;
  canonical_url?: string;
  og_title?: string;
  og_description?: string;
  og_image?: string;
  schema_type?: string;
  updated_at?: string;
  previous_post?: { title: string; slug: string } | null;
  next_post?: { title: string; slug: string } | null;
}

export interface WorkExperience {
  id: number;
  company_name: string;
  company_logo: string | null;
  job_title: string;
  start_date: string;
  end_date?: string;
  is_current: boolean;
  description: string;
  employment_type: string;
  work_mode: string;
  location: string;
  technologies_used: string;
  images?: Image[];
  show_on_home?: boolean;
}

export interface Education {
  id: number;
  institution: string;
  degree: string;
  field_of_study: string;
  start_date: string;
  end_date?: string;
  is_current: boolean;
  logo: string | null;
  grade?: string;
  location?: string;
  description: string;
  slug: string;
  images?: Image[];
  show_on_home?: boolean;
}

export interface Certificate {
  id: number;
  title: string;
  issuing_organization: string;
  organization_logo?: string;
  issue_date: string;
  credential_url: string;
  credential_id?: string;
  certificate_image: string | null;
  description?: string;
  skills: string;
  slug: string;
  images?: Image[];
  show_on_home?: boolean;
}

export interface Achievement {
  id: number;
  slug: string;
  title: string;
  achievement_type: string;
  issuer: string;
  date: string;
  description: string;
  url: string;
  image: string | null;
  images?: Image[];
  show_on_home?: boolean;
}

export interface Testimonial {
  id: number;
  slug: string;
  author_name: string;
  author_title: string;
  author_company: string;
  author_image: string | null;
  content: string;
  rating: number;
  relationship: string;
  linkedin_url: string;
  date: string;
  images?: Image[];
  show_on_home?: boolean;
}

export type ViewState = 
  | { type: 'HOME' }
  | { type: 'PROJECTS' }
  | { type: 'PROJECT_DETAIL'; slug: string }
  | { type: 'BLOG' }
  | { type: 'BLOG_DETAIL'; slug: string }
  | { type: 'CONTACT' }
  | { type: 'EXPERIENCE' }
  | { type: 'EXPERIENCE_DETAIL'; id: number }
  | { type: 'EDUCATION' }
  | { type: 'EDUCATION_DETAIL'; slug: string }
  | { type: 'SKILLS' }
  | { type: 'SKILL_DETAIL'; slug: string }
  | { type: 'CERTIFICATES' }
  | { type: 'CERTIFICATE_DETAIL'; slug: string }
  | { type: 'ACHIEVEMENTS' }
  | { type: 'ACHIEVEMENT_DETAIL'; slug: string }
  | { type: 'TESTIMONIALS' }
  | { type: 'TESTIMONIAL_DETAIL'; slug: string }
  | { type: 'GALLERY' };
