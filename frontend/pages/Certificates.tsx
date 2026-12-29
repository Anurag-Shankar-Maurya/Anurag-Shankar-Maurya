import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Award, ArrowRight, ArrowLeft, ExternalLink, HelpCircle } from 'lucide-react';
import Lightbox from '../components/Lightbox';
import Gallery from '../components/Gallery';
import { Button } from '../components/Button';
import { MetaTags } from '../components/MetaTags';
import { Breadcrumb, generateBreadcrumbs } from '../components/Breadcrumb';
import { Certificate, ViewState } from '../types';
import { api } from '../services/api';
import { SkeletonLoader } from '../components/SkeletonLoader';
import { EmptyState } from '../components/EmptyState';

export const CertificatesView: React.FC<{ certificates: Certificate[], onNavigate: (view: ViewState) => void }> = ({ certificates, onNavigate }) => {
  const [lbOpen, setLbOpen] = useState(false);
  const [lbImages, setLbImages] = useState<{ src: string; alt?: string; caption?: string }[]>([]);
  const [lbIndex, setLbIndex] = useState(0);

  const openSingle = (src: string, alt?: string) => {
    setLbImages([{ src, alt }]);
    setLbIndex(0);
    setLbOpen(true);
  };

  const schemaData = {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    "name": "Certificates & Badges | Anurag Shankar Maurya",
    "description": "Industry certifications, course credentials, and professional validations achieved by Anurag Shankar Maurya.",
    "url": "https://www.anuragshankarmaurya.in/certificates"
  };

  return (
    <main className="pt-32 pb-24 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto animate-fade-in-up">
       <MetaTags 
         title="Certificates & Badges | Anurag Shankar Maurya" 
         description="Industry certifications, course credentials, and professional validations achieved by Anurag Shankar Maurya." 
         canonical="https://www.anuragshankarmaurya.in/certificates"
         schemaData={schemaData}
       />
       <div className="flex items-center gap-4 mb-12">
        <div className="p-3 bg-white border border-[#E5E5E5] rounded-[1.5rem] text-black shadow-none"><Award className="w-8 h-8"/></div>
        <div>
           <h1 className="text-4xl font-extrabold text-black">Certificates</h1>
           <p className="text-[#4c4546] mt-2">Recognitions and professional validations.</p>
        </div>
      </div>

      {certificates.length === 0 ? (
        <EmptyState
          title="No Certificates Listed Yet"
          description="Course completions, technical credentials, and professional validations will be published here soon."
          icon={Award}
          actionText="Back to Home"
          onAction={() => onNavigate({ type: 'HOME' })}
          variant="general"
        />
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {certificates.map((cert, index) => (
            <Link 
              key={cert.id} 
              to={`/certificates/${cert.slug || String(cert.id)}`}
              className="block bg-white border border-[#E5E5E5] rounded-[3rem] overflow-hidden hover:border-black transition-all cursor-pointer group shadow-none" 
              style={{ animationDelay: `${index * 0.1}s` }}
            >
               <div className="h-40 bg-[#F2F2F2] border-b border-[#E5E5E5] relative overflow-hidden">
                 <div className="absolute inset-0 bg-[#1a1c1c]/5 z-10"></div>
                 {cert.certificate_image && (
                   <img 
                     onClick={(e) => { e.preventDefault(); e.stopPropagation(); if (cert.certificate_image) openSingle(cert.certificate_image, cert.title); }} 
                     src={cert.certificate_image} 
                     alt={cert.title} 
                     loading="lazy"
                     className="w-full h-full object-cover opacity-80 group-hover:opacity-100 group-hover:scale-105 transition-all duration-700 cursor-pointer"
                   />
                 )}
               </div>
               <div className="p-6">
                   <div className="flex items-start justify-between gap-4 mb-2">
                     <h3 className="font-bold text-black text-lg group-hover:text-black transition-colors leading-snug flex-1">{cert.title}</h3>
                     {cert.organization_logo && (
                       <div className="w-10 h-10 rounded-lg bg-[#f9f9f9] border border-[#E5E5E5] flex items-center justify-center shrink-0 p-1">
                         <img src={cert.organization_logo} alt={cert.issuing_organization} loading="lazy" className="max-w-full max-h-full object-contain" />
                       </div>
                     )}
                   </div>
                   <div className="text-sm font-semibold text-[#4c4546] mb-6">{cert.issuing_organization}</div>
                   <div className="flex items-center justify-between mt-auto pt-4 border-t border-[#E5E5E5]">
                      <span className="text-xs text-[#7e7576] font-semibold">{new Date(cert.issue_date).toLocaleDateString()}</span>
                      <span className="text-xs font-bold text-black flex items-center opacity-80 group-hover:opacity-100">View <ArrowRight className="w-3 h-3 ml-1 transition-transform group-hover:translate-x-1"/></span>
                   </div>
               </div>
            </Link>
          ))}
        </div>
      )}

      <Lightbox images={lbImages} initialIndex={lbIndex} isOpen={lbOpen} onClose={() => setLbOpen(false)} />
    </main>
  );
};

export const CertificateDetailView: React.FC<{ slug: string, onNavigate: (view: ViewState) => void }> = ({ slug, onNavigate }) => {
  const [cert, setCert] = useState<Certificate | null>(null);
  const [loading, setLoading] = useState(true);
  const [lbOpen, setLbOpen] = useState(false);

  useEffect(() => {
    api.getCertificateDetail(slug).then(setCert).catch(console.error).finally(() => setLoading(false));
  }, [slug]);

  if (loading) return <SkeletonLoader type="certificate-detail" />;
  if (!cert) {
    return (
      <main className="pt-32 pb-24 px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto animate-fade-in-up">
        <EmptyState
          title="Certificate Not Found"
          description="The professional certification or credential record you are looking for may have been moved, renamed, or is currently unavailable."
          icon={HelpCircle}
          actionText="Back to Certificates"
          onAction={() => onNavigate({ type: 'CERTIFICATES' })}
          variant="general"
        />
      </main>
    );
  }

  const schemaData = cert ? {
    "@context": "https://schema.org",
    "@type": "EducationalOccupationalCredential",
    "name": cert.title,
    "description": cert.description || `Professional certification: ${cert.title} issued by ${cert.issuing_organization}.`,
    "credentialCategory": "Certificate",
    "recognizedBy": {
      "@type": "Organization",
      "name": cert.issuing_organization
    },
    "url": cert.credential_url || `https://www.anuragshankarmaurya.in/certificates/${cert.slug || slug}`,
    "validIn": cert.credential_id || undefined
  } : undefined;

  return (
    <main className="pt-32 pb-24 px-4 sm:px-6 lg:px-8 max-w-5xl mx-auto animate-fade-in-up">
      <MetaTags 
        title={cert?.title ? `${cert.title} | Certificate | Anurag Shankar Maurya` : 'Certificates | Anurag Shankar Maurya'} 
        description={cert?.description || `Professional certification: ${cert.title} issued by ${cert.issuing_organization}.`} 
        canonical={`https://www.anuragshankarmaurya.in/certificates/${cert?.slug || slug}`}
        ogImage={cert?.certificate_image} 
        schemaData={schemaData}
      />
      <Breadcrumb 
        items={generateBreadcrumbs({ type: 'CERTIFICATE_DETAIL', slug: cert?.slug || slug }, cert?.title)} 
        onNavigate={onNavigate} 
      />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-start">
         <div className="order-2 md:order-1">
            <div className="flex items-center gap-4 mb-4">
              {cert.organization_logo && (
                <div className="w-12 h-12 rounded-xl bg-[#f9f9f9] border border-[#E5E5E5] flex items-center justify-center p-2">
                  <img src={cert.organization_logo} alt={cert.issuing_organization} loading="lazy" className="max-w-full max-h-full object-contain" />
                </div>
              )}
              <div className="text-black font-extrabold uppercase tracking-wide text-sm">{cert.issuing_organization}</div>
            </div>
            <h1 className="text-4xl md:text-5xl font-extrabold text-black mb-8 leading-tight">{cert.title}</h1>
            <div className="space-y-6 text-[#4c4546] text-lg mb-10">
              <p className="flex items-center gap-3 font-semibold"><span className="w-2 h-2 rounded-full bg-black"></span> Issued on: {new Date(cert.issue_date).toLocaleDateString()}</p>
              {cert.credential_id && (
                <p className="flex items-center gap-3 text-sm text-[#7e7576] font-mono tracking-wider"><span className="w-2 h-2 rounded-full bg-[#cfc4c5]"></span> ID: {cert.credential_id}</p>
              )}
              {cert.description && (
                <div className="prose prose-neutral max-w-none text-[#4c4546] text-base leading-relaxed mb-6 italic border-l-2 border-[#cfc4c5] pl-4 py-1">
                   <p className="whitespace-pre-wrap">{cert.description}</p>
                </div>
              )}
              {cert.credential_url && (
                <Button variant="primary" onClick={() => window.open(cert.credential_url, '_blank')} className="w-fit">
                  Verify Credential <ExternalLink className="w-4 h-4 ml-2"/>
                </Button>
              )}
            </div>
            <div className="pt-8 border-t border-[#E5E5E5]">
               <h3 className="text-xs font-bold text-[#7e7576] uppercase tracking-widest mb-4">Skills Validated</h3>
               <div className="flex flex-wrap gap-2">
                  {(cert.skills || '').split(',').map(s => s.trim()).filter(Boolean).map(s => (
                     <span key={s} className="px-3 py-1.5 bg-[#F2F2F2] border border-[#E5E5E5] rounded-full text-sm font-semibold text-black hover:border-black transition-colors cursor-default">{s}</span>
                  ))}
               </div>
            </div>
         </div>
         {cert.certificate_image && (
           <div className="bg-white border border-[#E5E5E5] p-2 rounded-[2rem] shadow-none order-1 md:order-2 hover:border-black transition-all">
              <button onClick={() => setLbOpen(true)} className="w-full block">
                <img src={cert.certificate_image} alt={cert.title} loading="lazy" className="w-full rounded-[1.5rem] cursor-pointer"/>
              </button>
           </div>
         )}
      </div>

      {cert.images && cert.images.length > 0 && (
        <div className="mt-8">
          <h3 className="text-lg font-bold text-black mb-4">Gallery</h3>
          <Gallery images={cert.images} />
        </div>
      )}

      {cert.certificate_image && (
        <Lightbox images={[{ src: cert.certificate_image, alt: cert.title }]} isOpen={lbOpen} onClose={() => setLbOpen(false)} />
      )}
    </main>
  );
};
