import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import KnowledgeBase from './components/KnowledgeBase/KnowledgeBase';
import TaskManager from './components/TaskManager/TaskManager';
import Analytics from './components/Analytics/Analytics';
import AIAssistant from './components/AIAssistant/AIAssistant';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/knowledge" replace />} />
          <Route path="knowledge" element={<KnowledgeBase />} />
          <Route path="tasks" element={<TaskManager />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="ai" element={<AIAssistant />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;