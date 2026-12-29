import React, { useState, useEffect, useCallback, Suspense, lazy } from 'react';
import { ViewState, BlogPost } from './types';
import { usePortfolioData } from './hooks/usePortfolioData';
import { Routes, Route, useNavigate, useLocation, useParams, Navigate } from 'react-router-dom';

// Components
import { Layout } from './components/Layout';
import { ReducedMotionWrapper } from './components/PageTransition';
import { SkeletonLoader } from './components/SkeletonLoader';

// Lazy Loaded Pages
const Home = lazy(() => import('./pages/Home').then(m => ({ default: m.Home })));
const ProjectsView = lazy(() => import('./pages/Projects').then(m => ({ default: m.ProjectsView })));
const ProjectDetailView = lazy(() => import('./pages/Projects').then(m => ({ default: m.ProjectDetailView })));
const BlogView = lazy(() => import('./pages/Blog').then(m => ({ default: m.BlogView })));
const BlogDetailView = lazy(() => import('./pages/Blog').then(m => ({ default: m.BlogDetailView })));
const Contact = lazy(() => import('./pages/Contact').then(m => ({ default: m.Contact })));
const ExperienceView = lazy(() => import('./pages/Experience').then(m => ({ default: m.ExperienceView })));
const ExperienceDetailView = lazy(() => import('./pages/Experience').then(m => ({ default: m.ExperienceDetailView })));
const EducationView = lazy(() => import('./pages/Education').then(m => ({ default: m.EducationView })));
const EducationDetailView = lazy(() => import('./pages/Education').then(m => ({ default: m.EducationDetailView })));
const SkillsView = lazy(() => import('./pages/Skills').then(m => ({ default: m.SkillsView })));
const SkillDetailView = lazy(() => import('./pages/Skills').then(m => ({ default: m.SkillDetailView })));
const CertificatesView = lazy(() => import('./pages/Certificates').then(m => ({ default: m.CertificatesView })));
const CertificateDetailView = lazy(() => import('./pages/Certificates').then(m => ({ default: m.CertificateDetailView })));
const AchievementsView = lazy(() => import('./pages/Achievements').then(m => ({ default: m.AchievementsView })));
const AchievementDetailView = lazy(() => import('./pages/Achievements').then(m => ({ default: m.AchievementDetailView })));
const TestimonialsView = lazy(() => import('./pages/Testimonials').then(m => ({ default: m.TestimonialsView })));
const TestimonialDetailView = lazy(() => import('./pages/Testimonials').then(m => ({ default: m.TestimonialDetailView })));
const GalleryView = lazy(() => import('./pages/Gallery').then(m => ({ default: m.GalleryView })));

const LoadingFallback = () => <SkeletonLoader type="home" />;

interface RouteWrapperProps {
  onNavigate: (view: ViewState) => void;
}

// Stable detail route wrappers declared outside App so they don't remount on render
const ProjectDetailRoute: React.FC<RouteWrapperProps> = ({ onNavigate }) => {
  const { slug } = useParams();
  if (!slug) return <div>Project not found</div>;
  return <ProjectDetailView slug={slug} onNavigate={onNavigate} />;
};

const BlogDetailRoute: React.FC<RouteWrapperProps & { posts: BlogPost[] }> = ({ onNavigate, posts }) => {
  const { slug } = useParams();
  if (!slug) return <div>Post not found</div>;
  return <BlogDetailView slug={slug} onNavigate={onNavigate} posts={posts} />;
};

const ExperienceDetailRoute: React.FC<RouteWrapperProps> = ({ onNavigate }) => {
  const { id } = useParams();
  if (!id) return <div>Not found</div>;
  return <ExperienceDetailView id={Number(id)} onNavigate={onNavigate} />;
};

const EducationDetailRoute: React.FC<RouteWrapperProps> = ({ onNavigate }) => {
  const { slug } = useParams();
  if (!slug) return <div>Not found</div>;
  return <EducationDetailView slug={slug} onNavigate={onNavigate} />;
};

const SkillDetailRoute: React.FC<RouteWrapperProps> = ({ onNavigate }) => {
  const { slug } = useParams();
  if (!slug) return <div>Not found</div>;
  return <SkillDetailView slug={slug} onNavigate={onNavigate} />;
};

const CertificateDetailRoute: React.FC<RouteWrapperProps> = ({ onNavigate }) => {
  const { slug } = useParams();
  if (!slug) return <div>Not found</div>;
  return <CertificateDetailView slug={slug} onNavigate={onNavigate} />;
};

const AchievementDetailRoute: React.FC<RouteWrapperProps> = ({ onNavigate }) => {
  const { slug } = useParams();
  if (!slug) return <div>Not found</div>;
  return <AchievementDetailView slug={slug} onNavigate={onNavigate} />;
};

const TestimonialDetailRoute: React.FC<RouteWrapperProps> = ({ onNavigate }) => {
  const { slug } = useParams();
  if (!slug) return <div>Not found</div>;
  return <TestimonialDetailView slug={slug} onNavigate={onNavigate} />;
};

const App: React.FC = () => {
  const [view, setView] = useState<ViewState>({ type: 'HOME' });
  const { 
    loading, profile, projects, featuredProjects, blogPosts, 
    experience, education, certificates, achievements, testimonials, skills, images
  } = usePortfolioData();

  const navigateHook = useNavigate();
  const location = useLocation();

  const pathFromView = (v: ViewState) => {
    switch (v.type) {
      case 'HOME': return '/';
      case 'PROJECTS': return '/projects';
      case 'PROJECT_DETAIL': return `/projects/${v.slug}`;
      case 'BLOG': return '/blog';
      case 'BLOG_DETAIL': return `/blog/${v.slug}`;
      case 'EXPERIENCE': return '/experience';
      case 'EXPERIENCE_DETAIL': return `/experience/${v.id}`;
      case 'EDUCATION': return '/education';
      case 'EDUCATION_DETAIL': return `/education/${v.slug}`;
      case 'SKILLS': return '/skills';
      case 'SKILL_DETAIL': return `/skills/${v.slug}`;
      case 'CERTIFICATES': return '/certificates';
      case 'CERTIFICATE_DETAIL': return `/certificates/${v.slug}`;
      case 'ACHIEVEMENTS': return '/achievements';
      case 'ACHIEVEMENT_DETAIL': return `/achievements/${v.slug}`;
      case 'TESTIMONIALS': return '/testimonials';
      case 'TESTIMONIAL_DETAIL': return `/testimonials/${v.slug}`;
      case 'CONTACT': return '/contact';
      case 'GALLERY': return '/gallery';
      default: return '/';
    }
  };

  const getViewFromPath = (pathname: string): ViewState => {
    if (pathname === '/' || pathname === '') return { type: 'HOME' };
    if (pathname === '/projects') return { type: 'PROJECTS' };
    if (pathname.startsWith('/projects/')) return { type: 'PROJECT_DETAIL', slug: pathname.split('/')[2] };
    if (pathname === '/blog' || pathname.startsWith('/blog/category/') || pathname.startsWith('/blog/tag/')) return { type: 'BLOG' };
    if (pathname.startsWith('/blog/')) return { type: 'BLOG_DETAIL', slug: pathname.split('/')[2] };
    if (pathname === '/contact') return { type: 'CONTACT' };
    if (pathname === '/experience') return { type: 'EXPERIENCE' };
    if (pathname.startsWith('/experience/')) return { type: 'EXPERIENCE_DETAIL', id: Number(pathname.split('/')[2]) };
    if (pathname === '/education') return { type: 'EDUCATION' };
    if (pathname.startsWith('/education/')) return { type: 'EDUCATION_DETAIL', slug: pathname.split('/')[2] };
    if (pathname === '/skills') return { type: 'SKILLS' };
    if (pathname.startsWith('/skills/')) return { type: 'SKILL_DETAIL', slug: pathname.split('/')[2] };
    if (pathname === '/certificates') return { type: 'CERTIFICATES' };
    if (pathname.startsWith('/certificates/')) return { type: 'CERTIFICATE_DETAIL', slug: pathname.split('/')[2] };
    if (pathname === '/achievements') return { type: 'ACHIEVEMENTS' };
    if (pathname.startsWith('/achievements/')) return { type: 'ACHIEVEMENT_DETAIL', slug: pathname.split('/')[2] };
    if (pathname === '/testimonials') return { type: 'TESTIMONIALS' };
    if (pathname.startsWith('/testimonials/')) return { type: 'TESTIMONIAL_DETAIL', slug: pathname.split('/')[2] };
    if (pathname === '/gallery') return { type: 'GALLERY' };
    return { type: 'HOME' };
  };

  useEffect(() => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
    setView(getViewFromPath(location.pathname));
  }, [location.pathname]);

  const navigateTo = useCallback((newView: ViewState) => {
    const path = pathFromView(newView);
    if (location.pathname !== path) {
      navigateHook(path);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
    setView(newView);
  }, [location.pathname, navigateHook]);

  if (loading && !profile) {
    return <LoadingFallback />;
  }

  return (
    <Layout view={view} onNavigate={navigateTo} profile={profile}>
      <ReducedMotionWrapper>
        <Suspense fallback={<SkeletonLoader type="home" />}>
          <Routes location={location}>
            <Route path="/" element={<Home profile={profile} featuredProjects={featuredProjects} blogPosts={blogPosts} skills={skills} experience={experience} education={education} certificates={certificates} achievements={achievements} testimonials={testimonials} galleryImages={images} onNavigate={navigateTo} />} />
            <Route path="/projects" element={<ProjectsView projects={projects} onNavigate={navigateTo} />} />
            <Route path="/projects/:slug" element={<ProjectDetailRoute onNavigate={navigateTo} />} />
            <Route path="/blog" element={<BlogView posts={blogPosts} onNavigate={navigateTo} />} />
            <Route path="/blog/category/:categorySlug" element={<BlogView posts={blogPosts} onNavigate={navigateTo} />} />
            <Route path="/blog/tag/:tagSlug" element={<BlogView posts={blogPosts} onNavigate={navigateTo} />} />
            <Route path="/blog/:slug" element={<BlogDetailRoute onNavigate={navigateTo} posts={blogPosts} />} />
            <Route path="/contact" element={<Contact profile={profile} />} />
            <Route path="/experience" element={<ExperienceView experience={experience} onNavigate={navigateTo} />} />
            <Route path="/experience/:id" element={<ExperienceDetailRoute onNavigate={navigateTo} />} />
            <Route path="/education" element={<EducationView education={education} onNavigate={navigateTo} />} />
            <Route path="/education/:slug" element={<EducationDetailRoute onNavigate={navigateTo} />} />
            <Route path="/skills" element={<SkillsView skills={skills} onNavigate={navigateTo} />} />
            <Route path="/skills/:slug" element={<SkillDetailRoute onNavigate={navigateTo} />} />
            <Route path="/certificates" element={<CertificatesView certificates={certificates} onNavigate={navigateTo} />} />
            <Route path="/certificates/:slug" element={<CertificateDetailRoute onNavigate={navigateTo} />} />
            <Route path="/achievements" element={<AchievementsView achievements={achievements} onNavigate={navigateTo} />} />
            <Route path="/achievements/:slug" element={<AchievementDetailRoute onNavigate={navigateTo} />} />
            <Route path="/testimonials" element={<TestimonialsView testimonials={testimonials} onNavigate={navigateTo} />} />
            <Route path="/testimonials/:slug" element={<TestimonialDetailRoute onNavigate={navigateTo} />} />
            <Route path="/gallery" element={<GalleryView onNavigate={navigateTo} />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </ReducedMotionWrapper>
    </Layout>
  );
};

export default App;
