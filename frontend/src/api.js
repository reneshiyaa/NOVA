import axios from 'axios';

const API_BASE = '/api';

const apiClient = axios.create({
  baseURL: API_BASE,
  timeout: 45000,
  headers: {
    'Content-Type': 'application/json'
  }
});

export const getSettings = async () => {
  const res = await apiClient.get('/settings');
  return res.data;
};

export const saveSettings = async (settingsData) => {
  const res = await apiClient.post('/settings', settingsData);
  return res.data;
};

export const runCalibration = async () => {
  const res = await apiClient.get('/calibration/run');
  return res.data;
};

export const processProject = async (projectData) => {
  const res = await apiClient.post('/project/process', projectData);
  return res.data;
};

export const processHack = async (hackData) => {
  const res = await apiClient.post('/hack/process', hackData);
  return res.data;
};

export const processPitch = async (pitchData) => {
  const res = await apiClient.post('/pitch/process', pitchData);
  return res.data;
};

export const exportPitchPPTX = async (exportData) => {
  const res = await apiClient.post('/pitch/export-pptx', exportData, {
    responseType: 'blob'
  });
  return res.data;
};

export const auditResumeText = async (resumeData) => {
  const res = await apiClient.post('/resume/audit', resumeData);
  return res.data;
};

export const uploadResumeFile = async (formData) => {
  const res = await apiClient.post('/resume/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return res.data;
};

export const challengeIdea = async (challengeData) => {
  const res = await apiClient.post('/adversarial/challenge', challengeData);
  return res.data;
};

export const analyzeIdea = async (ideaData) => {
  const res = await apiClient.post('/idea/analyze', ideaData);
  return res.data;
};

