from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
import django_filters
from django.db.models import Q
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from drf_spectacular.types import OpenApiTypes


from .models import (
    Image, Profile, SocialLink, Skill, Education,
    WorkExperience, Project, Certificate, Achievement,
    BlogCategory, BlogTag, BlogPost, Testimonial, ContactMessage,
    SiteConfiguration
)
from .serializers import (
    ImageSerializer, ProfileSerializer, ProfileDetailSerializer,
    SocialLinkSerializer, SkillSerializer, EducationSerializer,
    WorkExperienceSerializer, ProjectSerializer, ProjectDetailSerializer,
    CertificateSerializer, AchievementSerializer,
    BlogCategorySerializer, BlogTagSerializer, 
    BlogPostSerializer, BlogPostDetailSerializer, BlogPostListSerializer,
    TestimonialSerializer, ContactMessageSerializer, SiteConfigurationSerializer
)


# ============================================
# PROFILE VIEWSET
# ============================================

@extend_schema_view(
    list=extend_schema(tags=['Profile'], description='List all profiles'),
    retrieve=extend_schema(tags=['Profile'], description='Retrieve profile details with related data'),
)
class ProfileViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Profile model.
    GET /api/profile/ - List all profiles
    GET /api/profile/{id}/ - Retrieve single profile with full details
    """
    queryset = Profile.objects.all()
    permission_classes = [AllowAny]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProfileDetailSerializer
        return ProfileSerializer
    
    @action(detail=True, methods=['get'])
    def resume(self, request, pk=None):
        """Download resume file or redirect to external resume URL"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        profile = self.get_object()
        if profile.resume_file:
            return FileResponse(profile.resume_file.open('rb'), content_type=profile.resume_mime or 'application/pdf')
        if profile.resume_url:
            return redirect(profile.resume_url)
        return Response({'error': 'Resume not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'])
    def photo(self, request, pk=None):
        """Serve profile image (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        profile = self.get_object()
        if profile.profile_image_file:
            return FileResponse(profile.profile_image_file.open('rb'), content_type=profile.profile_image_mime or 'image/jpeg')
        if profile.profile_image_url:
            return redirect(profile.profile_image_url)
        return Response({'error': 'Photo not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# RELATED MODELS VIEWSETS
# ============================================

class SocialLinkViewSet(viewsets.ReadOnlyModelViewSet):
    """Social links for a profile"""
    queryset = SocialLink.objects.all()
    serializer_class = SocialLinkSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['profile', 'platform', 'show_on_home']


class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    """Skills for a profile"""
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['profile', 'skill_type', 'proficiency', 'show_on_home']


class EducationViewSet(viewsets.ReadOnlyModelViewSet):
    """Education history"""
    queryset = Education.objects.all()
    serializer_class = EducationSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['profile', 'is_current', 'show_on_home']

    @action(detail=True, methods=['get'])
    def logo(self, request, slug=None):
        """Serve institution logo (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        edu = self.get_object()
        if edu.logo_file:
            return FileResponse(edu.logo_file.open('rb'), content_type=edu.logo_mime or 'image/png')
        if edu.logo_url:
            return redirect(edu.logo_url)
        return Response({'error': 'Logo not found'}, status=status.HTTP_404_NOT_FOUND)


class WorkExperienceViewSet(viewsets.ReadOnlyModelViewSet):
    """Work experience history"""
    queryset = WorkExperience.objects.all()
    serializer_class = WorkExperienceSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['profile', 'employment_type', 'work_mode', 'is_current', 'show_on_home']
    search_fields = ['company_name', 'job_title', 'description', 'technologies_used']
    ordering_fields = ['start_date', 'company_name']

    @action(detail=True, methods=['get'])
    def logo(self, request, pk=None):
        """Serve company logo (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        work = self.get_object()
        if work.company_logo_file:
            return FileResponse(work.company_logo_file.open('rb'), content_type=work.company_logo_mime or 'image/png')
        if work.company_logo_url:
            return redirect(work.company_logo_url)
        return Response({'error': 'Logo not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# PROJECTS VIEWSET
# ============================================

@extend_schema_view(
    list=extend_schema(tags=['Projects'], description='List all visible projects'),
    retrieve=extend_schema(tags=['Projects'], description='Retrieve project details by slug'),
    featured=extend_schema(tags=['Projects'], description='Get featured projects'),
)
class ProjectViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Portfolio projects
    GET /api/projects/ - List all visible projects
    GET /api/projects/{slug}/ - Retrieve single project by slug
    GET /api/projects/featured/ - Get featured projects
    """
    queryset = Project.objects.filter(is_visible=True)
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['profile', 'status', 'is_featured', 'show_on_home']
    search_fields = ['title', 'short_description', 'description', 'technologies']
    ordering_fields = ['created_at', 'order', 'title']
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ProjectDetailSerializer
        return ProjectSerializer
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured projects"""
        projects = self.queryset.filter(is_featured=True)
        serializer = self.get_serializer(projects, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def image(self, request, slug=None):
        """Serve featured image (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        project = self.get_object()
        if project.featured_image_file:
            return FileResponse(project.featured_image_file.open('rb'), content_type=project.featured_image_mime or 'image/jpeg')
        if project.featured_image_url:
            return redirect(project.featured_image_url)
        return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# CERTIFICATES & ACHIEVEMENTS VIEWSETS
# ============================================

class CertificateViewSet(viewsets.ReadOnlyModelViewSet):
    """Professional certifications"""
    queryset = Certificate.objects.all()
    serializer_class = CertificateSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['profile', 'does_not_expire', 'show_on_home']
    search_fields = ['title', 'issuing_organization', 'skills']
    ordering_fields = ['issue_date', 'order']

    @action(detail=True, methods=['get'])
    def org_logo(self, request, slug=None):
        """Serve organization logo (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        cert = self.get_object()
        if cert.organization_logo_file:
            return FileResponse(cert.organization_logo_file.open('rb'), content_type=cert.organization_logo_mime or 'image/png')
        if cert.organization_logo_url:
            return redirect(cert.organization_logo_url)
        return Response({'error': 'Logo not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'])
    def cert_image(self, request, slug=None):
        """Serve certificate image (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        cert = self.get_object()
        if cert.certificate_image_file:
            return FileResponse(cert.certificate_image_file.open('rb'), content_type=cert.certificate_image_mime or 'image/jpeg')
        if cert.certificate_image_url:
            return redirect(cert.certificate_image_url)
        return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)


class AchievementViewSet(viewsets.ReadOnlyModelViewSet):
    """Awards, honors, and achievements"""
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['profile', 'achievement_type', 'show_on_home']
    search_fields = ['title', 'issuer', 'description']
    ordering_fields = ['date', 'order']

    @action(detail=True, methods=['get'])
    def image(self, request, slug=None):
        """Serve achievement image (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        achievement = self.get_object()
        if achievement.image_file:
            return FileResponse(achievement.image_file.open('rb'), content_type=achievement.image_mime or 'image/jpeg')
        if achievement.image_url:
            return redirect(achievement.image_url)
        return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# BLOG VIEWSETS
# ============================================

@extend_schema(tags=['Blog'])
class BlogCategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """Blog categories"""
    queryset = BlogCategory.objects.all()
    serializer_class = BlogCategorySerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'


@extend_schema(tags=['Blog'])
class BlogTagViewSet(viewsets.ReadOnlyModelViewSet):
    """Blog tags"""
    queryset = BlogTag.objects.all()
    serializer_class = BlogTagSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'


class BlogPostFilter(django_filters.rest_framework.FilterSet):
    category = django_filters.CharFilter(field_name='category__slug')
    tags = django_filters.CharFilter(field_name='tags__slug')
    profile = django_filters.NumberFilter(field_name='profile__id')
    is_featured = django_filters.BooleanFilter()
    show_on_home = django_filters.BooleanFilter()

    class Meta:
        model = BlogPost
        fields = ['profile', 'category', 'tags', 'is_featured', 'show_on_home']


@extend_schema_view(
    list=extend_schema(tags=['Blog'], description='List published blog posts (paginated)'),
    retrieve=extend_schema(tags=['Blog'], description='Retrieve blog post by slug (increments view count)'),
    featured=extend_schema(tags=['Blog'], description='Get featured blog posts'),
    by_category=extend_schema(tags=['Blog'], description='Get posts by category slug'),
    by_tag=extend_schema(tags=['Blog'], description='Get posts by tag slug'),
)
class BlogPostViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Blog posts with SEO support
    GET /api/blog/ - List published posts
    GET /api/blog/{slug}/ - Retrieve single post by slug
    GET /api/blog/featured/ - Get featured posts
    GET /api/blog/category/{category_slug}/ - Filter by category
    """
    queryset = BlogPost.objects.filter(status='published').select_related('category', 'profile').prefetch_related('tags')
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BlogPostFilter
    search_fields = ['title', 'excerpt', 'content', 'meta_keywords', 'tags__name']
    ordering_fields = ['published_at', 'views_count', 'reading_time']
    ordering = ['-published_at']
    
    def get_serializer_class(self):
        if self.action == 'list':
            return BlogPostListSerializer
        elif self.action == 'retrieve':
            return BlogPostDetailSerializer
        return BlogPostSerializer
    
    def retrieve(self, request, *args, **kwargs):
        """Increment view count when retrieving a post"""
        instance = self.get_object()
        instance.increment_views()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured blog posts"""
        posts = self.queryset.filter(is_featured=True)
        serializer = BlogPostListSerializer(posts, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='category/(?P<category_slug>[^/.]+)')
    def by_category(self, request, category_slug=None):
        """Get posts by category slug"""
        posts = self.queryset.filter(category__slug=category_slug)
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = BlogPostListSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)
        serializer = BlogPostListSerializer(posts, many=True, context={'request': request})
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='tag/(?P<tag_slug>[^/.]+)')
    def by_tag(self, request, tag_slug=None):
        """Get posts by tag slug"""
        posts = self.queryset.filter(tags__slug=tag_slug)
        page = self.paginate_queryset(posts)
        if page is not None:
            serializer = BlogPostListSerializer(page, many=True, context={'request': request})
            return self.get_paginated_response(serializer.data)
        serializer = BlogPostListSerializer(posts, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def image(self, request, slug=None):
        """Serve featured image (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        post = self.get_object()
        if post.featured_image_file:
            return FileResponse(post.featured_image_file.open('rb'), content_type=post.featured_image_mime or 'image/jpeg')
        if post.featured_image_url:
            return redirect(post.featured_image_url)
        return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'])
    def og_image(self, request, slug=None):
        """Serve OG image (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        post = self.get_object()
        if post.og_image_file:
            return FileResponse(post.og_image_file.open('rb'), content_type=post.og_image_mime or 'image/jpeg')
        if post.og_image_url:
            return redirect(post.og_image_url)
        return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# TESTIMONIALS VIEWSET
# ============================================

class TestimonialViewSet(viewsets.ReadOnlyModelViewSet):
    """Client/colleague testimonials"""
    queryset = Testimonial.objects.filter(is_visible=True)
    serializer_class = TestimonialSerializer
    permission_classes = [AllowAny]
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['profile', 'is_featured', 'rating', 'show_on_home']
    ordering_fields = ['date', 'order', 'rating']
    
    @action(detail=False, methods=['get'])
    def featured(self, request):
        """Get featured testimonials"""
        testimonials = self.queryset.filter(is_featured=True)
        serializer = self.get_serializer(testimonials, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def photo(self, request, slug=None):
        """Serve author image (redirect to external URL or stream file)"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        testimonial = self.get_object()
        if testimonial.author_image_file:
            return FileResponse(testimonial.author_image_file.open('rb'), content_type=testimonial.author_image_mime or 'image/jpeg')
        if testimonial.author_image_url:
            return redirect(testimonial.author_image_url)
        return Response({'error': 'Photo not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# CONTACT MESSAGE VIEWSET
# ============================================

from rest_framework.throttling import ScopedRateThrottle


@extend_schema_view(
    create=extend_schema(tags=['Contact'], description='Submit contact form'),
)
class ContactMessageViewSet(viewsets.ModelViewSet):
    """
    Contact form submissions
    POST /api/contact/ - Submit contact form
    """
    queryset = ContactMessage.objects.all()
    serializer_class = ContactMessageSerializer
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'contact'
    http_method_names = ['post']  # Only allow POST for public API
    
    def create(self, request, *args, **kwargs):
        """Create a new contact message"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(
            {'message': 'Thank you for your message. We will get back to you soon!'},
            status=status.HTTP_201_CREATED
        )


# ============================================
# IMAGE VIEWSET
# ============================================

class ImageViewSet(viewsets.ReadOnlyModelViewSet):
    """Gallery images"""
    queryset = Image.objects.all()
    serializer_class = ImageSerializer
    permission_classes = [AllowAny]
    lookup_field = 'uuid'
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['image_type', 'content_type', 'object_id', 'show_on_home']

    @action(detail=True, methods=['get'])
    def data(self, request, uuid=None):
        """Return image (redirect to external URL or stream file) using UUID"""
        from django.http import FileResponse
        from django.shortcuts import redirect
        image = self.get_object()
        if image.image_file:
            return FileResponse(image.image_file.open('rb'), content_type=image.mime_type or 'image/jpeg')
        if image.image_url:
            return redirect(image.image_url)
        return Response({'error': 'Image not found'}, status=status.HTTP_404_NOT_FOUND)


# ============================================
# SITE CONFIGURATION VIEWSET
# ============================================

@extend_schema_view(
    list=extend_schema(tags=['Configuration'], description='Get site configuration for frontend'),
)
class SiteConfigurationViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for SiteConfiguration.
    GET /api/config/ - Get the current site configuration
    """
    queryset = SiteConfiguration.objects.all()
    serializer_class = SiteConfigurationSerializer
    permission_classes = [AllowAny]
    
    def get_queryset(self):
        # Always return the singleton configuration
        return SiteConfiguration.objects.filter(pk=1)
    
    @action(detail=False, methods=['get'])
    def current(self, request):
        """Get current site configuration - preferred endpoint"""
        config = SiteConfiguration.get_config()
        serializer = self.get_serializer(config)
        return Response(serializer.data)


# ============================================
# UNIFIED PORTFOLIO DATA VIEW
# ============================================

from rest_framework.views import APIView
import time
import threading
import logging
from django.core.cache import cache
from django.db.models.signals import post_save, post_delete

logger = logging.getLogger('django')

# Cache configuration key
CACHE_KEY = 'portfolio_homepage_data_payload'

class PortfolioDataView(APIView):
    """
    Unified API endpoint for fetching all portfolio datasets in a single request.
    GET /api/portfolio-data/
    """
    permission_classes = [AllowAny]
    
    def get(self, request, *args, **kwargs):
        # 1. Try to fetch from Django's shared cache first (e.g. locmem, redis, file, db)
        cached_data = cache.get(CACHE_KEY)
        if cached_data is not None:
            logger.debug("[PORTFOLIO-DATA-CACHE] Serving home page dataset from cache.")
            return Response(cached_data)
            
        # 2. Cache miss -> Fetch and build the payload
        start_time = time.time()
        timings = {}
        from django.db.models import Prefetch
        
        # Define prefetch rules for generic images with content_type pre-fetched
        image_prefetch = Prefetch(
            'images',
            queryset=Image.objects.select_related('content_type')
        )
        
        # 1. Profile Detail
        t_start = time.time()
        profile_obj = Profile.objects.prefetch_related(
            Prefetch('social_links', queryset=SocialLink.objects.all()),
            Prefetch('skills', queryset=Skill.objects.all()),
            image_prefetch
        ).first()
        profile_data = None
        if profile_obj:
            profile_data = ProfileDetailSerializer(profile_obj, context={'request': request}).data
        timings['1_profile'] = (time.time() - t_start) * 1000
            
        # 2. Projects (all visible)
        t_start = time.time()
        projects = Project.objects.filter(is_visible=True).order_by('order', '-created_at')
        projects_data = ProjectSerializer(projects, many=True, context={'request': request}).data
        timings['2_projects'] = (time.time() - t_start) * 1000
        
        # 3. Featured & Show on Home Projects
        t_start = time.time()
        featured_projects = Project.objects.filter(is_visible=True, is_featured=True, show_on_home=True).order_by('order', '-created_at')
        featured_projects_data = ProjectSerializer(featured_projects, many=True, context={'request': request}).data
        timings['3_featured_projects'] = (time.time() - t_start) * 1000
        
        # 4. Blog posts shown on home
        t_start = time.time()
        blog_posts = BlogPost.objects.filter(status='published', show_on_home=True).select_related('category', 'profile').prefetch_related('tags').order_by('-published_at')
        blog_posts_data = BlogPostListSerializer(blog_posts, many=True, context={'request': request}).data
        timings['4_blog_posts'] = (time.time() - t_start) * 1000
        
        # 5. Work Experience
        t_start = time.time()
        experience = WorkExperience.objects.prefetch_related(image_prefetch).all().order_by('-start_date')
        experience_data = WorkExperienceSerializer(experience, many=True, context={'request': request}).data
        timings['5_experience'] = (time.time() - t_start) * 1000
        
        # 6. Education
        t_start = time.time()
        education = Education.objects.prefetch_related(image_prefetch).all().order_by('-start_date')
        education_data = EducationSerializer(education, many=True, context={'request': request}).data
        timings['6_education'] = (time.time() - t_start) * 1000
        
        # 7. Certificates
        t_start = time.time()
        certificates = Certificate.objects.prefetch_related(image_prefetch).all().order_by('-issue_date')
        certificates_data = CertificateSerializer(certificates, many=True, context={'request': request}).data
        timings['7_certificates'] = (time.time() - t_start) * 1000
        
        # 8. Achievements
        t_start = time.time()
        achievements = Achievement.objects.prefetch_related(image_prefetch).all().order_by('-date')
        achievements_data = AchievementSerializer(achievements, many=True, context={'request': request}).data
        timings['8_achievements'] = (time.time() - t_start) * 1000
        
        # 9. Testimonials
        t_start = time.time()
        testimonials = Testimonial.objects.prefetch_related(image_prefetch).filter(is_visible=True, is_featured=True).order_by('order', '-date')
        testimonials_data = TestimonialSerializer(testimonials, many=True, context={'request': request}).data
        timings['9_testimonials'] = (time.time() - t_start) * 1000
        
        # 10. Skills (limit 1000 like getSkills did)
        t_start = time.time()
        skills = Skill.objects.all().order_by('order')[:1000]
        skills_data = SkillSerializer(skills, many=True, context={'request': request}).data
        timings['10_skills'] = (time.time() - t_start) * 1000
        
        # 11. Images (show_on_home=True)
        t_start = time.time()
        images = Image.objects.select_related('content_type').filter(show_on_home=True).order_by('order')[:100]
        images_data = ImageSerializer(images, many=True, context={'request': request}).data
        timings['11_images'] = (time.time() - t_start) * 1000
        
        duration = time.time() - start_time
        
        response_payload = {
            'profile': profile_data,
            'projects': projects_data,
            'featuredProjects': featured_projects_data,
            'blogPosts': blog_posts_data,
            'experience': experience_data,
            'education': education_data,
            'certificates': certificates_data,
            'achievements': achievements_data,
            'testimonials': testimonials_data,
            'skills': skills_data,
            'images': images_data
        }
        
        # Cache the payload infinitely (timeout=None) until explicitly invalidated by signals
        cache.set(CACHE_KEY, response_payload, timeout=None)
        
        # Write to logger (production/syslog)
        logger.info(
            f"[PORTFOLIO-DATA] Unified request processed and cached. "
            f"Execution time: {duration:.4f} seconds."
        )
        logger.debug(
            "[PORTFOLIO-DATA-BREAKDOWN] %s",
            ", ".join(f"{section}={ms:.2f}ms" for section, ms in sorted(timings.items())),
        )
        
        return Response(response_payload)


# ============================================
# CACHE INVALIDATION SIGNALS
# ============================================

# ============================================
# SITEMAP VIEW
# ============================================

from xml.sax.saxutils import escape as xml_escape
from django.http import HttpResponse
from django.utils import timezone
from django.conf import settings


class SitemapView(APIView):
    """
    Generate dynamic sitemap.xml based on backend data.
    GET /api/sitemap/
    """
    permission_classes = [AllowAny]
    
    def get(self, request, *args, **kwargs):
        cached_xml = cache.get('sitemap_xml_payload')
        if cached_xml:
            return HttpResponse(cached_xml, content_type='application/xml')

        # Get base URL from settings (SITE_URL)
        base_url = str(getattr(settings, 'SITE_URL', request.build_absolute_uri('/'))).rstrip('/')
        
        # Static pages
        static_pages = [
            {'url': '/', 'changefreq': 'daily', 'priority': '1.0'},
            {'url': '/projects', 'changefreq': 'weekly', 'priority': '0.8'},
            {'url': '/blog', 'changefreq': 'daily', 'priority': '0.8'},
            {'url': '/contact', 'changefreq': 'monthly', 'priority': '0.7'},
            {'url': '/experience', 'changefreq': 'monthly', 'priority': '0.6'},
            {'url': '/education', 'changefreq': 'monthly', 'priority': '0.6'},
            {'url': '/skills', 'changefreq': 'monthly', 'priority': '0.6'},
            {'url': '/certificates', 'changefreq': 'monthly', 'priority': '0.6'},
            {'url': '/achievements', 'changefreq': 'monthly', 'priority': '0.6'},
            {'url': '/testimonials', 'changefreq': 'monthly', 'priority': '0.6'},
            {'url': '/gallery', 'changefreq': 'weekly', 'priority': '0.5'},
        ]
        
        # Dynamic pages from database
        dynamic_urls = []
        
        # Projects
        projects = Project.objects.filter(is_visible=True).only('slug', 'updated_at')
        for project in projects:
            dynamic_urls.append({
                'url': f'/projects/{project.slug}',
                'changefreq': 'weekly',
                'priority': '0.7',
                'lastmod': project.updated_at.date().isoformat() if project.updated_at else None
            })
        
        # Blog posts
        blog_posts = BlogPost.objects.filter(status='published').only('slug', 'updated_at', 'published_at')
        for post in blog_posts:
            lastmod = post.updated_at or post.published_at
            dynamic_urls.append({
                'url': f'/blog/{post.slug}',
                'changefreq': 'weekly',
                'priority': '0.7',
                'lastmod': lastmod.date().isoformat() if lastmod else None
            })
        
        # Blog categories
        categories = BlogCategory.objects.all().only('slug')
        for cat in categories:
            dynamic_urls.append({
                'url': f'/blog/category/{cat.slug}',
                'changefreq': 'weekly',
                'priority': '0.5'
            })
        
        # Blog tags
        tags = BlogTag.objects.all().only('slug')
        for tag in tags:
            dynamic_urls.append({
                'url': f'/blog/tag/{tag.slug}',
                'changefreq': 'weekly',
                'priority': '0.4'
            })
        
        # Certificates
        certificates = Certificate.objects.all().only('slug', 'issue_date')
        for cert in certificates:
            dynamic_urls.append({
                'url': f'/certificates/{cert.slug}',
                'changefreq': 'monthly',
                'priority': '0.6',
                'lastmod': cert.issue_date.isoformat() if cert.issue_date else None
            })
        
        # Achievements
        achievements = Achievement.objects.all().only('slug', 'date')
        for ach in achievements:
            dynamic_urls.append({
                'url': f'/achievements/{ach.slug}',
                'changefreq': 'monthly',
                'priority': '0.6',
                'lastmod': ach.date.isoformat() if ach.date else None
            })
        
        # Testimonials
        testimonials = Testimonial.objects.filter(is_visible=True).only('slug', 'date')
        for test in testimonials:
            dynamic_urls.append({
                'url': f'/testimonials/{test.slug}',
                'changefreq': 'monthly',
                'priority': '0.5',
                'lastmod': test.date.isoformat() if test.date else None
            })
        
        # Skills detail
        skills = Skill.objects.all().only('slug')
        for sk in skills:
            dynamic_urls.append({
                'url': f'/skills/{sk.slug}',
                'changefreq': 'monthly',
                'priority': '0.6'
            })

        # Education detail
        educations = Education.objects.all().only('slug')
        for edu in educations:
            dynamic_urls.append({
                'url': f'/education/{edu.slug}',
                'changefreq': 'monthly',
                'priority': '0.6'
            })

        # Work Experience detail
        experiences = WorkExperience.objects.all().only('id')
        for exp in experiences:
            dynamic_urls.append({
                'url': f'/experience/{exp.id}',
                'changefreq': 'monthly',
                'priority': '0.6'
            })
        
        # Build XML
        xml_parts = ['<?xml version="1.0" encoding="UTF-8"?>']
        xml_parts.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
        
        # Add static pages
        for page in static_pages:
            xml_parts.append('  <url>')
            xml_parts.append(f'    <loc>{xml_escape(base_url + page["url"])}</loc>')
            xml_parts.append(f'    <changefreq>{xml_escape(page["changefreq"])}</changefreq>')
            xml_parts.append(f'    <priority>{xml_escape(page["priority"])}</priority>')
            xml_parts.append('  </url>')
        
        # Add dynamic pages
        for page in dynamic_urls:
            xml_parts.append('  <url>')
            xml_parts.append(f'    <loc>{xml_escape(base_url + page["url"])}</loc>')
            xml_parts.append(f'    <changefreq>{xml_escape(page["changefreq"])}</changefreq>')
            xml_parts.append(f'    <priority>{xml_escape(page["priority"])}</priority>')
            if page.get('lastmod'):
                xml_parts.append(f'    <lastmod>{xml_escape(page["lastmod"])}</lastmod>')
            xml_parts.append('  </url>')
        
        xml_parts.append('</urlset>')
        
        xml_content = '\n'.join(xml_parts)
        cache.set('sitemap_xml_payload', xml_content, timeout=86400)
        return HttpResponse(xml_content, content_type='application/xml')


# ============================================
# LLMS.TXT VIEW
# ============================================

class LLMsTxtView(APIView):
    """
    Generate dynamic llms.txt standard summary for AI agents, crawlers, and LLMs.
    GET /api/llms.txt/
    """
    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        cached_txt = cache.get('llms_txt_payload')
        if cached_txt:
            return HttpResponse(cached_txt, content_type='text/markdown; charset=utf-8')

        import os
        profile = Profile.objects.first()
        base_url = str(getattr(settings, 'SITE_URL', request.build_absolute_uri('/'))).rstrip('/')
        if 'backend.' in base_url:
            base_url = base_url.replace('backend.', 'www.') if 'www.' not in base_url else base_url.replace('backend.', '')

        frontend_url = os.environ.get('FRONTEND_URL')
        if frontend_url:
            base_url = frontend_url.rstrip('/')

        full_name = profile.full_name if profile else "Anurag Shankar Maurya"
        headline = (
            profile.headline
            if profile and profile.headline
            else "Android & Full-Stack Developer | AI & Software Developer | Django Backend Architect specializing in Generative AI, React, Kotlin, and scalable distributed systems."
        )

        backend_url = os.environ.get('BACKEND_URL') or getattr(settings, 'BACKEND_URL', None) or request.build_absolute_uri('/').rstrip('/')
        api_url = f"{backend_url}/api/"

        lines = [
            f"# {full_name}",
            "",
            f"> {headline}",
            "",
            "## Profile Summary",
            f"- Name: {full_name}",
            f"- Website: {base_url}",
            f"- Portfolio API: {api_url}",
        ]

        # Social links
        for sl in SocialLink.objects.all():
            if sl.platform and sl.url:
                lines.append(f"- {sl.platform.capitalize()}: {sl.url}")
        lines.append(f"- Contact: {base_url}/contact")
        lines.append("")

        # Technical skills grouped by category
        skills = Skill.objects.all().order_by('order', 'name')
        if skills.exists():
            lines.append("## Core Technical Capabilities")
            type_labels = {
                'language': 'Languages',
                'backend-dev': 'Backend & Frameworks',
                'frontend-dev': 'Frontend & UI',
                'mobile-app-dev': 'Mobile Engineering',
                'ai-ml': 'AI & LLM Systems',
                'database': 'Databases & Storage',
                'devops': 'Cloud & DevOps',
                'frameworks': 'Frameworks & Libraries',
                'softwares': 'Tools & Software',
                'others': 'Other Technical Skills',
            }
            grouped = {}
            for sk in skills:
                st = sk.skill_type or 'others'
                grouped.setdefault(st, []).append(sk.name)

            for st, names in grouped.items():
                label = type_labels.get(st, st.replace('-', ' ').title())
                lines.append(f"- {label}: {', '.join(names)}")
            lines.append("")

        # Featured Projects
        projects = Project.objects.filter(is_visible=True).order_by('-is_featured', 'order', '-id')
        if projects.exists():
            lines.append("## Featured Projects")
            for proj in projects:
                desc = proj.short_description or (proj.description[:180] + '...' if proj.description else '')
                lines.append(f"- [{proj.title}]({base_url}/projects/{proj.slug}): {desc}")
            lines.append("")

        # Blog Articles & Guides
        blog_posts = BlogPost.objects.filter(status='published').order_by('-published_at', '-id')
        if blog_posts.exists():
            lines.append("## Blog Articles & Guides")
            for post in blog_posts:
                desc = post.excerpt or post.meta_description or ""
                lines.append(f"- [{post.title}]({base_url}/blog/{post.slug}): {desc}")
            lines.append("")

        # Resources & Endpoints
        lines.append("## Resources & Endpoints")
        lines.append(f"- Sitemap XML: {base_url}/sitemap.xml")
        lines.append(f"- Skills Index: {base_url}/skills")
        lines.append(f"- Experience Timeline: {base_url}/experience")
        lines.append(f"- Education & Credentials: {base_url}/education")
        lines.append(f"- All Projects: {base_url}/projects")
        lines.append(f"- All Articles: {base_url}/blog")
        lines.append("")

        output_txt = "\n".join(lines) + "\n"
        cache.set('llms_txt_payload', output_txt, timeout=86400)
        return HttpResponse(output_txt, content_type='text/markdown; charset=utf-8')



def clear_portfolio_cache(sender, **kwargs):
    cache.delete(CACHE_KEY)
    cache.delete('sitemap_xml_payload')
    cache.delete('llms_txt_payload')

    # Invalidate static / archive bot cache pages
    static_bot_keys = [
        '/',
        '/blog', '/blog/',
        '/projects', '/projects/',
        '/experience', '/experience/',
        '/education', '/education/',
        '/skills', '/skills/',
        '/certificates', '/certificates/',
        '/achievements', '/achievements/',
        '/testimonials', '/testimonials/',
        '/contact', '/contact/',
        '/gallery', '/gallery/',
    ]
    for k in static_bot_keys:
        cache.delete(f'bot_html:{k}')

    instance = kwargs.get('instance')
    changed_path = None
    if instance:
        slug_val = getattr(instance, 'slug', None)
        id_val = getattr(instance, 'id', None)

        if sender.__name__ == 'BlogPost' and slug_val:
            changed_path = f"/blog/{slug_val}"
            cache.delete(f'bot_html:/blog/{slug_val}')
            cache.delete(f'bot_html:/blog/{slug_val}/')
        elif sender.__name__ == 'BlogCategory' and slug_val:
            changed_path = f"/blog/category/{slug_val}"
            cache.delete(f'bot_html:/blog/category/{slug_val}')
            cache.delete(f'bot_html:/blog/category/{slug_val}/')
        elif sender.__name__ == 'BlogTag' and slug_val:
            changed_path = f"/blog/tag/{slug_val}"
            cache.delete(f'bot_html:/blog/tag/{slug_val}')
            cache.delete(f'bot_html:/blog/tag/{slug_val}/')
        elif sender.__name__ == 'Project' and slug_val:
            changed_path = f"/projects/{slug_val}"
            cache.delete(f'bot_html:/projects/{slug_val}')
            cache.delete(f'bot_html:/projects/{slug_val}/')
        elif sender.__name__ == 'WorkExperience' and id_val:
            changed_path = f"/experience/{id_val}"
            cache.delete(f'bot_html:/experience/{id_val}')
            cache.delete(f'bot_html:/experience/{id_val}/')
        elif sender.__name__ == 'Education':
            if slug_val:
                changed_path = f"/education/{slug_val}"
                cache.delete(f'bot_html:/education/{slug_val}')
                cache.delete(f'bot_html:/education/{slug_val}/')
            if id_val:
                cache.delete(f'bot_html:/education/{id_val}')
                cache.delete(f'bot_html:/education/{id_val}/')
        elif sender.__name__ == 'Skill' and slug_val:
            changed_path = f"/skills/{slug_val}"
            cache.delete(f'bot_html:/skills/{slug_val}')
            cache.delete(f'bot_html:/skills/{slug_val}/')
        elif sender.__name__ == 'Certificate':
            if slug_val:
                changed_path = f"/certificates/{slug_val}"
                cache.delete(f'bot_html:/certificates/{slug_val}')
                cache.delete(f'bot_html:/certificates/{slug_val}/')
            if id_val:
                cache.delete(f'bot_html:/certificates/{id_val}')
                cache.delete(f'bot_html:/certificates/{id_val}/')
        elif sender.__name__ == 'Achievement':
            if slug_val:
                changed_path = f"/achievements/{slug_val}"
                cache.delete(f'bot_html:/achievements/{slug_val}')
                cache.delete(f'bot_html:/achievements/{slug_val}/')
            if id_val:
                cache.delete(f'bot_html:/achievements/{id_val}')
                cache.delete(f'bot_html:/achievements/{id_val}/')
        elif sender.__name__ == 'Testimonial':
            if slug_val:
                changed_path = f"/testimonials/{slug_val}"
                cache.delete(f'bot_html:/testimonials/{slug_val}')
                cache.delete(f'bot_html:/testimonials/{slug_val}/')
            if id_val:
                cache.delete(f'bot_html:/testimonials/{id_val}')
                cache.delete(f'bot_html:/testimonials/{id_val}/')

    logger.debug("[PORTFOLIO-DATA-CACHE] Cache invalidated due to model update: %s", sender.__name__)

    # Real-time IndexNow ping if enabled
    if changed_path and getattr(settings, 'INDEXNOW_AUTO_PING', False):
        def _ping_indexnow(target_path):
            try:
                import requests
                key = getattr(settings, 'INDEXNOW_KEY', '5a81a08dfa98441485d3eb40be011e28')
                base_url = str(getattr(settings, 'SITE_URL', 'https://www.anuragshankarmaurya.in')).rstrip('/')
                full_url = f"{base_url}{'' if target_path.startswith('/') else '/'}{target_path}"
                requests.get(f"https://api.indexnow.org/indexnow?url={full_url}&key={key}", timeout=5)
            except Exception:
                pass

        threading.Thread(target=_ping_indexnow, args=(changed_path,), daemon=True).start()

# Auto-clear cache when any model that constructs the homepage payload is edited/deleted
for model in [Profile, SocialLink, Skill, Education, WorkExperience, Project, Certificate, Achievement, BlogCategory, BlogTag, BlogPost, Testimonial, Image]:
    post_save.connect(clear_portfolio_cache, sender=model)
    post_delete.connect(clear_portfolio_cache, sender=model)

