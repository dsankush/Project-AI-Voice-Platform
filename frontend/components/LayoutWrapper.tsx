'use client';

import { usePathname, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import Sidebar from './Sidebar';

export default function LayoutWrapper({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [isChecking, setIsChecking] = useState(true);
  
  // Check authentication
  useEffect(() => {
    const noAuthPages = ['/login', '/register', '/', '/auth/login', '/auth/register'];
    
    if (noAuthPages.includes(pathname)) {
      setIsChecking(false);
      return;
    }

    // Small delay to ensure localStorage is ready
    const checkAuth = setTimeout(() => {
      const token = localStorage.getItem('token');
      
      if (!token) {
        console.log('❌ No token found, redirecting to login');
        router.push('/login');
      } else {
        console.log('✅ Token found, user is authenticated');
      }
      setIsChecking(false);
    }, 50);

    return () => clearTimeout(checkAuth);
  }, [pathname, router]);
  
  // Pages that don't need sidebar
  const noSidebarPages = ['/login', '/register', '/', '/auth/login', '/auth/register'];
  const showSidebar = !noSidebarPages.includes(pathname);

  // Show loading while checking auth
  if (isChecking && !noSidebarPages.includes(pathname)) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (showSidebar) {
    return (
      <div className="flex">
        <Sidebar />
        <main className="lg:ml-64 min-h-screen bg-[#0A0A0A] p-4 md:p-6 lg:p-8 pt-16 lg:pt-8">
          {children}
        </main>
      </div>
    );
  }

  return <>{children}</>;
}