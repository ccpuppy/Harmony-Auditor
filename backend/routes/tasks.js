const express = require('express');
const router = express.Router();
const { queryAll, queryOne, runSql } = require('../models/init');

router.get('/', (req, res) => {
  try {
    const { status, priority, sort } = req.query;
    let query = 'SELECT * FROM tasks WHERE 1=1';
    const params = [];

    if (status) {
      query += ' AND status = ?';
      params.push(status);
    }

    if (priority) {
      query += ' AND priority = ?';
      params.push(priority);
    }

    if (sort === 'priority') {
      query += ' ORDER BY CASE priority WHEN \'high\' THEN 1 WHEN \'medium\' THEN 2 WHEN \'low\' THEN 3 END, due_date ASC';
    } else if (sort === 'due_date') {
      query += ' ORDER BY due_date ASC NULLS LAST';
    } else if (sort === 'created') {
      query += ' ORDER BY created_at DESC';
    } else {
      query += ' ORDER BY CASE priority WHEN \'high\' THEN 1 WHEN \'medium\' THEN 2 WHEN \'low\' THEN 3 END, due_date ASC';
    }

    const tasks = queryAll(query, params);
    res.json(tasks);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/export', (req, res) => {
  try {
    const tasks = queryAll('SELECT * FROM tasks ORDER BY created_at DESC');
    res.json({
      exportDate: new Date().toISOString(),
      count: tasks.length,
      data: tasks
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
      if (item.title) {
        runSql('INSERT INTO tasks (title, description, priority, status, due_date) VALUES (?, ?, ?, ?, ?)', [
          item.title,
          item.description || '',
          item.priority || 'medium',
          item.status || 'todo',
          item.due_date || null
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
      message: `成功导入 ${imported} 个任务${skipped > 0 ? `，跳过 ${skipped} 条无效数据` : ''}`
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.post('/', (req, res) => {
  try {
    const { title, description, priority, due_date } = req.body;
    if (!title) {
      return res.status(400).json({ error: 'Title is required' });
    }
    const result = runSql('INSERT INTO tasks (title, description, priority, due_date) VALUES (?, ?, ?, ?)', [title, description || '', priority || 'medium', due_date || null]);
    res.status(201).json({
      id: result.lastInsertRowid,
      title,
      description: description || '',
      priority: priority || 'medium',
      status: 'todo',
      due_date: due_date || null
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.put('/:id', (req, res) => {
  try {
    const { id } = req.params;
    const { title, description, priority, status, due_date } = req.body;
    const result = runSql('UPDATE tasks SET title = ?, description = ?, priority = ?, status = ?, due_date = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?', [title, description || '', priority || 'medium', status || 'todo', due_date || null, id]);
    if (result.changes === 0) {
      return res.status(404).json({ error: 'Task not found' });
    }
    res.json({ id, title, description, priority, status, due_date });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.patch('/:id/status', (req, res) => {
  try {
    const { id } = req.params;
    const { status } = req.body;
    if (!['todo', 'in_progress', 'done'].includes(status)) {
      return res.status(400).json({ error: 'Invalid status' });
    }
    const result = runSql('UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?', [status, id]);
    if (result.changes === 0) {
      return res.status(404).json({ error: 'Task not found' });
    }
    res.json({ id, status });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.delete('/:id', (req, res) => {
  try {
    const { id } = req.params;
    const result = runSql('DELETE FROM tasks WHERE id = ?', [id]);
    if (result.changes === 0) {
      return res.status(404).json({ error: 'Task not found' });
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
    const result = runSql(`DELETE FROM tasks WHERE id IN (${placeholders})`, ids);

    res.json({
      success: true,
      deleted: result.changes,
      message: `成功删除 ${result.changes} 个任务`
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.post('/batch-status', (req, res) => {
  try {
    const { ids, status } = req.body;
    if (!Array.isArray(ids) || ids.length === 0) {
      return res.status(400).json({ error: 'IDs must be a non-empty array' });
    }
    if (!['todo', 'in_progress', 'done'].includes(status)) {
      return res.status(400).json({ error: 'Invalid status' });
    }

    const placeholders = ids.map(() => '?').join(',');
    const result = runSql(`UPDATE tasks SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id IN (${placeholders})`, [status, ...ids]);

    res.json({
      success: true,
      updated: result.changes,
      message: `成功更新 ${result.changes} 个任务状态`
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;