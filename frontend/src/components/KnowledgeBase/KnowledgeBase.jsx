import React, { useState, useEffect } from 'react';
import axios from 'axios';

function KnowledgeBase() {
  const [items, setItems] = useState([]);
  const [tags, setTags] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTag, setSelectedTag] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  const [selectedItems, setSelectedItems] = useState([]);
  const [showImportModal, setShowImportModal] = useState(false);
  const [importData, setImportData] = useState('');
  const [formData, setFormData] = useState({ title: '', content: '', tags: '' });

  useEffect(() => {
    fetchItems();
    fetchTags();
  }, [searchTerm, selectedTag]);

  const fetchItems = async () => {
    try {
      const params = {};
      if (searchTerm) params.search = searchTerm;
      if (selectedTag) params.tag = selectedTag;
      const response = await axios.get('/api/knowledge', { params });
      setItems(response.data);
    } catch (error) {
      console.error('Failed to fetch knowledge items:', error);
    }
  };

  const fetchTags = async () => {
    try {
      const response = await axios.get('/api/knowledge/tags');
      setTags(response.data);
    } catch (error) {
      console.error('Failed to fetch tags:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingItem) {
        await axios.put(`/api/knowledge/${editingItem.id}`, formData);
      } else {
        await axios.post('/api/knowledge', formData);
      }
      setShowModal(false);
      setEditingItem(null);
      setFormData({ title: '', content: '', tags: '' });
      fetchItems();
      fetchTags();
    } catch (error) {
      console.error('Failed to save knowledge item:', error);
    }
  };

  const handleEdit = (item) => {
    setEditingItem(item);
    setFormData({ title: item.title, content: item.content, tags: item.tags });
    setShowModal(true);
  };

  const handleDelete = async (id) => {
    if (window.confirm('确定要删除这条知识吗？')) {
      try {
        await axios.delete(`/api/knowledge/${id}`);
        fetchItems();
        fetchTags();
        setSelectedItems(prev => prev.filter(i => i !== id));
      } catch (error) {
        console.error('Failed to delete knowledge item:', error);
      }
    }
  };

  const handleBatchDelete = async () => {
    if (selectedItems.length === 0) return;
    if (window.confirm(`确定要删除选中的 ${selectedItems.length} 条知识吗？`)) {
      try {
        await axios.post('/api/knowledge/batch-delete', { ids: selectedItems });
        fetchItems();
        fetchTags();
        setSelectedItems([]);
      } catch (error) {
        console.error('Failed to batch delete:', error);
      }
    }
  };

  const handleExport = async () => {
    try {
      const response = await axios.get('/api/knowledge/export');
      const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `knowledge-export-${new Date().toISOString().split('T')[0]}.json`;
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
      const response = await axios.post('/api/knowledge/import', { data: items });
      alert(response.data.message);
      setShowImportModal(false);
      setImportData('');
      fetchItems();
      fetchTags();
    } catch (error) {
      alert('导入失败，请检查JSON格式');
      console.error('Failed to import:', error);
    }
  };

  const toggleSelect = (id) => {
    setSelectedItems(prev =>
      prev.includes(id) ? prev.filter(i => i !== id) : [...prev, id]
    );
  };

  const toggleSelectAll = () => {
    if (selectedItems.length === items.length) {
      setSelectedItems([]);
    } else {
      setSelectedItems(items.map(i => i.id));
    }
  };

  const openAddModal = () => {
    setEditingItem(null);
    setFormData({ title: '', content: '', tags: '' });
    setShowModal(true);
  };

  return (
    <div>
      <div className="page-header">
        <h2>📚 知识库管理</h2>
        <p>管理您的个人知识，支持标签分类和快速搜索</p>
      </div>

      <div className="search-bar">
        <input
          type="text"
          placeholder="搜索知识库..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
        />
        <button className="btn btn-primary" onClick={openAddModal}>+ 添加知识</button>
      </div>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        {tags.length > 0 && (
          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <span style={{ fontSize: '0.875rem', color: '#6b7280' }}>标签:</span>
            <span
              className={`tag tag-filter ${selectedTag === '' ? 'active' : ''}`}
              onClick={() => setSelectedTag('')}
            >
              全部
            </span>
            {tags.map(tag => (
              <span
                key={tag}
                className={`tag tag-filter ${selectedTag === tag ? 'active' : ''}`}
                onClick={() => setSelectedTag(tag)}
              >
                {tag}
              </span>
            ))}
          </div>
        )}

        <div style={{ display: 'flex', gap: '8px' }}>
          <button className="btn btn-sm btn-secondary" onClick={handleExport}>📥 导出</button>
          <button className="btn btn-sm btn-secondary" onClick={() => setShowImportModal(true)}>📤 导入</button>
          {selectedItems.length > 0 && (
            <button className="btn btn-sm btn-danger" onClick={handleBatchDelete}>
              🗑️ 删除选中 ({selectedItems.length})
            </button>
          )}
        </div>
      </div>

      {items.length === 0 ? (
        <div className="empty-state">
          <div className="empty-state-icon">📭</div>
          <p>知识库为空，添加您的第一条知识吧！</p>
        </div>
      ) : (
        <div className="knowledge-list">
          <div style={{ display: 'flex', alignItems: 'center', padding: '8px 16px', background: '#f3f4f6', borderRadius: '8px', marginBottom: '8px' }}>
            <input
              type="checkbox"
              checked={selectedItems.length === items.length && items.length > 0}
              onChange={toggleSelectAll}
              style={{ marginRight: '12px' }}
            />
            <span style={{ fontSize: '0.875rem', color: '#6b7280' }}>
              全选 ({selectedItems.length}/{items.length})
            </span>
          </div>
          {items.map(item => (
            <div key={item.id} className="knowledge-item" style={{ opacity: selectedItems.includes(item.id) ? 0.7 : 1 }}>
              <div style={{ display: 'flex', alignItems: 'flex-start' }}>
                <input
                  type="checkbox"
                  checked={selectedItems.includes(item.id)}
                  onChange={() => toggleSelect(item.id)}
                  style={{ marginRight: '12px', marginTop: '4px' }}
                />
                <div style={{ flex: 1 }}>
                  <div className="knowledge-item-header">
                    <h3 className="knowledge-item-title">{item.title}</h3>
                    <div className="knowledge-item-actions">
                      <button className="btn btn-sm btn-secondary" onClick={() => handleEdit(item)}>编辑</button>
                      <button className="btn btn-sm btn-danger" onClick={() => handleDelete(item.id)}>删除</button>
                    </div>
                  </div>
                  <p className="knowledge-item-content">{item.content}</p>
                  {item.tags && item.tags.split(',').filter(t => t.trim()).map((tag, idx) => (
                    <span key={idx} className="tag">{tag.trim()}</span>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <div className="modal-overlay" onClick={() => setShowModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 className="modal-title">{editingItem ? '编辑知识' : '添加知识'}</h3>
              <button className="modal-close" onClick={() => setShowModal(false)}>&times;</button>
            </div>
            <form onSubmit={handleSubmit}>
              <div className="input-group">
                <label>标题</label>
                <input
                  type="text"
                  value={formData.title}
                  onChange={e => setFormData({ ...formData, title: e.target.value })}
                  required
                />
              </div>
              <div className="input-group">
                <label>内容</label>
                <textarea
                  value={formData.content}
                  onChange={e => setFormData({ ...formData, content: e.target.value })}
                  required
                />
              </div>
              <div className="input-group">
                <label>标签 (用逗号分隔)</label>
                <input
                  type="text"
                  value={formData.tags}
                  onChange={e => setFormData({ ...formData, tags: e.target.value })}
                  placeholder="工作, 学习, 笔记"
                />
              </div>
              <div className="modal-footer">
                <button type="button" className="btn btn-secondary" onClick={() => setShowModal(false)}>取消</button>
                <button type="submit" className="btn btn-primary">{editingItem ? '保存' : '添加'}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showImportModal && (
        <div className="modal-overlay" onClick={() => setShowImportModal(false)}>
          <div className="modal" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <h3 className="modal-title">📤 导入知识</h3>
              <button className="modal-close" onClick={() => setShowImportModal(false)}>&times;</button>
            </div>
            <div style={{ padding: '16px' }}>
              <p style={{ marginBottom: '12px', fontSize: '0.875rem', color: '#6b7280' }}>
                请粘贴JSON格式的知识数据，格式: [{"{"}"}title: "标题", content: "内容", tags: "标签"{"}"}]
              </p>
              <textarea
                style={{ width: '100%', minHeight: '200px', padding: '12px', border: '1px solid #ddd', borderRadius: '8px' }}
                value={importData}
                onChange={e => setImportData(e.target.value)}
                placeholder='[{"title": "知识标题", "content": "知识内容", "tags": "标签1,标签2"}]'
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

export default KnowledgeBase;