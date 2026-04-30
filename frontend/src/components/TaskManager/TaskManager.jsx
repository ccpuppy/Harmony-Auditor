import React, { useState, useEffect } from 'react';
import axios from 'axios';
import dayjs from 'dayjs';

function TaskManager() {
  const [tasks, setTasks] = useState([]);
  const [showModal, setShowModal] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [filter, setFilter] = useState({ status: '', priority: '' });
  const [sort, setSort] = useState('priority');
  const [selectedTasks, setSelectedTasks] = useState([]);
  const [showImportModal, setShowImportModal] = useState(false);
  const [importData, setImportData] = useState('');
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    priority: 'medium',
    due_date: ''
  });

  useEffect(() => {
    fetchTasks();
  }, [filter, sort]);

  const fetchTasks = async () => {
    try {
      const params = {};
      if (filter.status) params.status = filter.status;
      if (filter.priority) params.priority = filter.priority;
      if (sort) params.sort = sort;
      const response = await axios.get('/api/tasks', { params });
      setTasks(response.data);
    } catch (error) {
      console.error('Failed to fetch tasks:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingTask) {
        await axios.put(`/api/tasks/${editingTask.id}`, {
          ...formData,
          status: editingTask.status
        });
      } else {
        await axios.post('/api/tasks', formData);
      }
      setShowModal(false);
      setEditingTask(null);
      resetForm();
      fetchTasks();
    } catch (error) {
      console.error('Failed to save task:', error);
    }
  };

  const handleStatusChange = async (task, newStatus) => {
    try {
      await axios.patch(`/api/tasks/${task.id}/status`, { status: newStatus });
      fetchTasks();
    } catch (error) {
      console.error('Failed to update task status:', error);
    }
  };

  const handleDelete = async (id) => {
    if (window.confirm('确定要删除这个任务吗？')) {
      try {
        await axios.delete(`/api/tasks/${id}`);
        fetchTasks();
        setSelectedTasks(prev => prev.filter(i => i !== id));
      } catch (error) {
        console.error('Failed to delete task:', error);
      }
    }
  };

  const handleBatchDelete = async () => {
    if (selectedTasks.length === 0) return;
    if (window.confirm(`确定要删除选中的 ${selectedTasks.length} 个任务吗？`)) {
      try {
        await axios.post('/api/tasks/batch-delete', { ids: selectedTasks });
        fetchTasks();
        setSelectedTasks([]);
      } catch (error) {
        console.error('Failed to batch delete:', error);
      }
    }
  };

  const handleBatchStatusChange = async (status) => {
    if (selectedTasks.length === 0) return;
    try {
      await axios.post('/api/tasks/batch-status', { ids: selectedTasks, status });
      fetchTasks();
      setSelectedTasks([]);
    } catch (error) {
      console.error('Failed to batch update:', error);
    }
  };

  const handleExport = async () => {
    try {
      const response = await axios.get('/api/tasks/export');
      const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `tasks-export-${new Date().toISOString().split('T')[0]}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Failed to export:', error);
    }
  };

  const handleImport = async () => {
    try {
      const data = JSON.parse(importData);
      const items = Array.isArray(data) ? data : data.data || [];
      const response = await axios.post('/api/tasks/import', { data: items });
      alert(response.data.message);
      setShowImportModal(false);
      setImportData('');
      fetchTasks();
    } catch (error) {
      alert('导入失败，请检查JSON格式');
      console.error('Failed to import:', error);
    }
  };

  const handleEdit = (task) => {
    setEditingTask(task);
    setFormData({
      title: task.title,
      description: task.description || '',
      priority: task.priority,
      due_date: task.due_date || ''
    });
    setShowModal(true);
  };

  const resetForm = () => {
    setFormData({
      title: '',
      description: '',
      priority: 'medium',
      due_date: ''
    });
  };

  const getPriorityClass = (priority) => {
    return `priority-badge priority-${priority}`;
  };

  const isOverdue = (task) => {
    return task.due_date && dayjs(task.due_date).isBefore(dayjs(), 'day') && task.status !== 'done';
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'done': return '✅';
      case 'in_progress': return '🔄';
      default: return '⬜';
    }
  };

  const toggleSelect = (id) => {
    setSelectedTasks(prev =>
      prev.includes(id) ? prev.filter(i => i !== id) : [...prev, id]
    );
  };

  const toggleSelectAll = () => {
    if (selectedTasks.length === tasks.length) {
      setSelectedTasks([]);
    } else {
      setSelectedTasks(tasks.map(t => t.id));
    }
  };

  return (
    <div>
      <div className="page-header">
        <h2>✅ 任务管理</h2>
        <p>创建和管理任务，设置优先级和截止日期</p>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <div className="filters" style={{ display: 'flex', gap: '12px' }}>
          <select
            className="filter-select"
            value={filter.status}
            onChange={e => setFilter({ ...filter, status: e.target.value })}
          >
            <option value="">全部状态</option>
            <option value="todo">待办</option>
            <option value="in_progress">进行中</option>
            <option value="done">已完成</option>
          </select>
          <select
            className="filter-select"
            value={filter.priority}
            onChange={e => setFilter({ ...filter, priority: e.target.value })}
          >
            <option value="">全部优先级</option>
            <option value="high">高优先级</option>
            <option value="medium">中优先级</option>
            <option value="low">低优先级</option>
          </select>
          <select
            className="filter-select"
            value={sort}
            onChange={e => setSort(e.target.value)}
          >
            <option value="priority">按优先级</option>
            <option value="due_date">按截止日期</option>
            <option value="created">按创建时间</option>
          </select>
        </div>
        <div style={{ display: 'flex', gap: '8px' }}>
          <button className="btn btn-sm btn-secondary" onClick={handleExport}>📥 导出</button>
          <button className="btn btn-sm btn-secondary" onClick={() => setShowImportModal(true)}>📤 导入</button>
          <button className="btn btn-primary" onClick={() => { resetForm(); setEditingTask(null); setShowModal(true); }}>
            + 创建任务
          </button>
        </div>
      </div>

      {selectedTasks.length > 0 && (
        <div style={{
          display: 'flex',
          gap: '12px',
          padding: '12px 16px',
          background: '#eff6ff',
          borderRadius: '8px',
          marginBottom: '16px',
          alignItems: 'center'
        }}>
          <span style={{ fontWeight: '600' }}>已选中 {selectedTasks.length} 个任务:</span>
          <button className="btn btn-sm btn-success" onClick={() => handleBatchStatusChange('done')}>标记完成</button>
          <button className="btn btn-sm btn-warning" onClick={() => handleBatchStatusChange('todo')}>标记待办</button>
          <button className="btn btn-sm btn-danger" onClick={handleBatchDelete}>🗑️ 批量删除</button>
          <button className="btn btn-sm btn-secondary" onClick={() => setSelectedTasks([])}>取消选择</button>
        </div>
      )}

      {tasks.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📋</div>
          <p>暂无任务，创建一个新任务开始吧！</p>
        </div>
      ) : (
        <div className="task-list">
          <div style={{ display: 'flex', alignItems: 'center', padding: '8px 16px', background: '#f3f4f6', borderRadius: '8px', marginBottom: '8px' }}>
            <input
              type="checkbox"
              checked={selectedTasks.length === tasks.length && tasks.length > 0}
              onChange={toggleSelectAll}
              style={{ marginRight: '12px' }}
            />
            <span style={{ fontSize: '0.875rem', color: '#6b7280' }}>
              全选 ({selectedTasks.length}/{tasks.length})
            </span>
          </div>
          {tasks.map(task => (
            <div
              key={task.id}
              className="task-item"
              style={{
                borderLeft: isOverdue(task) ? '4px solid #ef4444' : 'none',
                opacity: selectedTasks.includes(task.id) ? 0.7 : 1
              }}
            >
              <input
                type="checkbox"
                className="task-checkbox"
                checked={selectedTasks.includes(task.id)}
                onChange={() => toggleSelect(task.id)}
              />
              <input
                type="checkbox"
                className="task-checkbox"
                checked={task.status === 'done'}
                onChange={() => handleStatusChange(task, task.status === 'done' ? 'todo' : 'done')}
                style={{ marginLeft: '8px' }}
              />
              <div className="task-info">
                <div className={`task-title ${task.status === 'done' ? 'completed' : ''}`}>
                  {getStatusIcon(task.status)} {task.title}
                </div>
                <div className="task-meta">
                  <span className={getPriorityClass(task.priority)}>
                    {task.priority === 'high' ? '高' : task.priority === 'medium' ? '中' : '低'}
                  </span>
                  {task.due_date && (
                    <span style={{ color: isOverdue(task) ? '#ef4444' : 'inherit' }}>
                      {isOverdue(task) ? '⚠️ ' : ''}截止: {dayjs(task.due_date).format('YYYY-MM-DD')}
                    </span>
                  )}
                </div>
                {task.description && (
                  <p style={{ fontSize: '0.875rem', color: '#6b7280', marginTop: '8px' }}>{task.description}</p>
                )}
              </div>
              <div className="task-item-actions" style={{ display: 'flex', gap: '8px' }}>
                {task.status !== 'done' && (
                  <button
                    className="btn btn-sm btn-secondary"
                    onClick={() => handleStatusChange(task, 'in_progress')}
                  >
                    开始
                  </button>
                )}
                <button className="btn btn-sm btn-secondary" onClick={() => handleEdit(task)}>编辑</button>
                <button className="btn btn-sm btn-danger" onClick={() => handleDelete(task.id)}>删除</button>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 className="modal-title">{editingTask ? '编辑任务' : '创建任务'}</h3>
              <button className="modal-close" onClick={() => setShowModal(false)}>&times;</button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="input-group">
                <label>任务标题</label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={e => setFormData({ ...formData, title: e.target.value })}
                  required
                />
              </div>
              <div className="input-group">
                <label>描述 (可选)</label>
                <textarea
                  value={formData.description}
                  onChange={e => setFormData({ ...formData, description: e.target.value })}
                />
              </div>
              <div className="input-group">
                <label>优先级</label>
                <select
                  value={formData.priority}
                  onChange={e => setFormData({ ...formData, priority: e.target.value })}
                >
                  <option value="high">高</option>
                  <option value="medium">中</option>
                  <option value="low">低</option>
                </select>
              </div>
              <div className="input-group">
                <label>截止日期 (可选)</label>
                <input
                  type="date"
                  value={formData.due_date}
                  onChange={e => setFormData({ ...formData, due_date: e.target.value })}
                />
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>取消</button>
                <button type="submit" className="btn btn-primary">{editingTask ? '保存' : '创建'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showImportModal && (
        <div className="modal-overlay" onClick={() => setShowImportModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 className="modal-title">📤 导入任务</h3>
              <button className="modal-close" onClick={() => setShowImportModal(false)}>&times;</button>
            </div>
            <div style={{ padding: '16px' }}>
              <p style={{ marginBottom: '12px', fontSize: '0.875rem', color: '#6b7280' }}>
                请粘贴JSON格式的任务数据
              </p>
              <textarea
                style={{ width: '100%', minHeight: '200px', padding: '12px', border: '1px solid #ddd', borderRadius: '8px' }}
                value={importData}
                onChange={e => setImportData(e.target.value)}
                placeholder='[{"title": "任务标题", "description": "描述", "priority": "high", "due_date": "2024-12-31"}]'
              />
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px', marginTop: '16px' }}>
                <button className="btn btn-secondary" onClick={() => setShowImportModal(false)}>取消</button>
                <button className="btn btn-primary" onClick={handleImport}>导入</button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default TaskManager;