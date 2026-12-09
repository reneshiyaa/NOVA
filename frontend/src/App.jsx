import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import LandingPage from './components/LandingPage';
import IdeaModule from './components/IdeaModule';
import ProjectModule from './components/ProjectModule';
import HackModule from './components/HackModule';
import PitchModule from './components/PitchModule';
import ResumeModule from './components/ResumeModule';
import CalibrationView from './components/CalibrationView';
import SettingsModal from './components/SettingsModal';
import WorkspaceModal from './components/WorkspaceModal';
import { getSettings } from './api';

export default function App() {
  const getPageFromPath = (path) => {
    if (path === '/idea') return 'idea';
    if (path === '/project') return 'project';
    if (path === '/hack') return 'hack';
    if (path === '/pitch') return 'pitch';
    if (path === '/resume') return 'resume';
    if (path === '/calibration') return 'calibration';
    return 'home';
  };

  const [currentPage, setCurrentPage] = useState(() => getPageFromPath(window.location.pathname));
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [providerInfo, setProviderInfo] = useState(null);
  const [selectedWorkspaceSurvivor, setSelectedWorkspaceSurvivor] = useState(null);

  const fetchProviderInfo = async () => {
    try {
      const info = await getSettings();
      setProviderInfo(info);
    } catch (e) {
      console.warn("Could not fetch backend settings", e);
    }
  };

  useEffect(() => {
    fetchProviderInfo();

    const handlePopState = () => {
      setCurrentPage(getPageFromPath(window.location.pathname));
    };

    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  const handleNavigate = (page) => {
    setCurrentPage(page);
    const path = page === 'home' ? '/' : `/${page}`;
    if (window.location.pathname !== path) {
      window.history.pushState({}, '', path);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div data-theme={currentPage} className="min-h-screen flex flex-col font-sans transition-colors duration-300" style={{ backgroundColor: 'var(--page-bg)', color: 'var(--text-primary)' }}>
      <Header
        currentPage={currentPage}
        onNavigate={handleNavigate}
        onOpenSettings={() => setIsSettingsOpen(true)}
        providerInfo={providerInfo}
      />

      <main className="flex-1 max-w-[1080px] w-full mx-auto px-6 py-4">
        {currentPage === 'home' && (
          <LandingPage
            onNavigate={handleNavigate}
          />
        )}
        {currentPage === 'idea' && (
          <IdeaModule
            onNavigate={handleNavigate}
            onSelectWorkspace={(survivor) => setSelectedWorkspaceSurvivor(survivor)}
          />
        )}
        {currentPage === 'project' && (
          <ProjectModule
            onNavigate={handleNavigate}
            onSelectWorkspace={(survivor) => setSelectedWorkspaceSurvivor(survivor)}
          />
        )}
        {currentPage === 'hack' && (
          <HackModule
            onNavigate={handleNavigate}
            onSelectWorkspace={(survivor) => setSelectedWorkspaceSurvivor(survivor)}
          />
        )}
        {currentPage === 'pitch' && (
          <PitchModule
            onNavigate={handleNavigate}
          />
        )}
        {currentPage === 'resume' && (
          <ResumeModule
            onNavigate={handleNavigate}
          />
        )}
        {currentPage === 'calibration' && (
          <CalibrationView
            onNavigate={handleNavigate}
          />
        )}
      </main>

      <footer className="border-t border-[var(--card-border)] bg-[var(--page-bg)] py-4 text-center text-xs text-[var(--text-muted)]">
        <p className="font-semibold text-[var(--text-secondary)]">NOVA — Evidence-Backed Differentiation Engine</p>
      </footer>

      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        providerInfo={providerInfo}
        onSettingsUpdated={fetchProviderInfo}
      />

      <WorkspaceModal
        survivor={selectedWorkspaceSurvivor}
        onClose={() => setSelectedWorkspaceSurvivor(null)}
      />
    </div>
  );
}
