const express = require('express');
const router = express.Router();
const { queryAll, queryOne, runSql } = require('../models/init');

router.get('/', (req, res) => {
  try {
    const { search, tag } = req.query;
    let query = 'SELECT * FROM knowledge WHERE 1=1';
    const params = [];

    if (search) {
      query += ' AND (title LIKE ? OR content LIKE ?)';
      params.push(`%${search}%`, `%${search}%`);
    }

    if (tag) {
      query += ' AND tags LIKE ?';
      params.push(`%${tag}%`);
    }

    query += ' ORDER BY updated_at DESC';
    const items = queryAll(query, params);
    res.json(items);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/tags', (req, res) => {
  try {
    const items = queryAll('SELECT tags FROM knowledge');
    const tagSet = new Set();
    items.forEach(item => {
      if (item.tags) {
        item.tags.split(',').forEach(t => {
          const trimmed = t.trim();
          if (trimmed) tagSet.add(trimmed);
        });
      }
    });
    res.json(Array.from(tagSet));
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/export', (req, res) => {
  try {
    const items = queryAll('SELECT * FROM knowledge ORDER BY created_at DESC');
    res.json({
      exportDate: new Date().toISOString(),
      count: items.length,
      data: items
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.post('/import', (req, res) => {
  try {
    const { data } = req.body;
    if (!Array.isArray(data)) {
      return res.status(400).json({ error: 'Data must be an array' });
    }

    let imported = 0;
    let skipped = 0;

    for (const item of data) {
      if (item.title && item.content) {
        runSql('INSERT INTO knowledge (title, content, tags) VALUES (?, ?, ?)', [
          item.title,
          item.content,
          item.tags || ''
        ]);
        imported++;
      } else {
        skipped++;
      }
    }

    res.json({
      success: true,
      imported,
      skipped,
      message: `成功导入 ${imported} 条知识${skipped > 0 ? `，跳过 ${skipped} 条无效数据` : ''}`
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.post('/', (req, res) => {
  try {
    const { title, content, tags } = req.body;
    if (!title || !content) {
      return res.status(400).json({ error: 'Title and content are required' });
    }
    const result = runSql('INSERT INTO knowledge (title, content, tags) VALUES (?, ?, ?)', [title, content, tags || '']);
    res.status(201).json({ id: result.lastInsertRowid, title, content, tags: tags || '' });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.put('/:id', (req, res) => {
  try {
    const { id } = req.params;
    const { title, content, tags } = req.body;
    const result = runSql('UPDATE knowledge SET title = ?, content = ?, tags = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?', [title, content, tags || '', id]);
    if (result.changes === 0) {
      return res.status(404).json({ error: 'Knowledge item not found' });
    }
    res.json({ id, title, content, tags: tags || '' });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.delete('/:id', (req, res) => {
  try {
    const { id } = req.params;
    const result = runSql('DELETE FROM knowledge WHERE id = ?', [id]);
    if (result.changes === 0) {
      return res.status(404).json({ error: 'Knowledge item not found' });
    }
    res.json({ message: 'Deleted successfully' });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.post('/batch-delete', (req, res) => {
  try {
    const { ids } = req.body;
    if (!Array.isArray(ids) || ids.length === 0) {
      return res.status(400).json({ error: 'IDs must be a non-empty array' });
    }

    const placeholders = ids.map(() => '?').join(',');
    const result = runSql(`DELETE FROM knowledge WHERE id IN (${placeholders})`, ids);

    res.json({
      success: true,
      deleted: result.changes,
      message: `成功删除 ${result.changes} 条知识`
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;