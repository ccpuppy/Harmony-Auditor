import React from 'react';
import { Outlet, NavLink } from 'react-router-dom';

function Layout() {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h1>AI 职场助手</h1>
        </div>
        <ul className="sidebar-nav">
          <li>
            <NavLink to="/knowledge" className={({ isActive }) => isActive ? 'active' : ''}>
              📚 知识库
            </NavLink>
          </li>
          <li>
            <NavLink to="/tasks" className={({ isActive }) => isActive ? 'active' : ''}>
              ✅ 任务管理
            </NavLink>
          </li>
          <li>
            <NavLink to="/analytics" className={({ isActive }) => isActive ? 'active' : ''}>
              📊 数据分析
            </NavLink>
          </li>
          <li>
            <NavLink to="/ai" className={({ isActive }) => isActive ? 'active' : ''}>
              🤖 AI 助手
            </NavLink>
          </li>
        </ul>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  );
}

export default Layout;