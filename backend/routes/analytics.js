const express = require('express');
const router = express.Router();
const { queryAll, queryOne } = require('../models/init');

router.get('/overview', (req, res) => {
  try {
    const totalTasks = queryOne('SELECT COUNT(*) as count FROM tasks')?.count || 0;
    const completedTasks = queryOne('SELECT COUNT(*) as count FROM tasks WHERE status = ?', ['done'])?.count || 0;
    const totalKnowledge = queryOne('SELECT COUNT(*) as count FROM knowledge')?.count || 0;

    const tasksByStatus = queryAll(`
      SELECT status, COUNT(*) as count
      FROM tasks
      GROUP BY status
    `);

    const upcomingTasks = queryAll(`
      SELECT * FROM tasks
      WHERE status != 'done' AND due_date IS NOT NULL
      ORDER BY due_date ASC
      LIMIT 5
    `);

    const overdueTasks = queryAll(`
      SELECT COUNT(*) as count FROM tasks
      WHERE due_date < DATE('now') AND status != 'done'
    `);

    res.json({
      totalTasks,
      completedTasks,
      totalKnowledge,
      completionRate: totalTasks > 0 ? Math.round((completedTasks / totalTasks) * 100) : 0,
      tasksByStatus: tasksByStatus.reduce((acc, item) => { acc[item.status] = item.count; return acc; }, {}),
      upcomingTasks,
      overdueTasks: overdueTasks?.[0]?.count || 0
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/task-stats', (req, res) => {
  try {
    const byPriority = queryAll(`
      SELECT priority, COUNT(*) as count
      FROM tasks
      GROUP BY priority
    `);

    const byStatus = queryAll(`
      SELECT status, COUNT(*) as count
      FROM tasks
      GROUP BY status
    `);

    const recentCompletions = queryAll(`
      SELECT DATE(updated_at) as date, COUNT(*) as count
      FROM tasks
      WHERE status = 'done' AND updated_at >= DATE('now', '-7 days')
      GROUP BY DATE(updated_at)
      ORDER BY date ASC
    `);

    const completionTrend = queryAll(`
      SELECT 
        strftime('%Y-%m', updated_at) as month,
        COUNT(*) as count
      FROM tasks
      WHERE status = 'done' AND updated_at >= DATE('now', '-6 months')
      GROUP BY strftime('%Y-%m', updated_at)
      ORDER BY month ASC
    `);

    res.json({
      byPriority: byPriority.reduce((acc, item) => { acc[item.priority] = item.count; return acc; }, { high: 0, medium: 0, low: 0 }),
      byStatus: byStatus.reduce((acc, item) => { acc[item.status] = item.count; return acc; }, { todo: 0, in_progress: 0, done: 0 }),
      recentCompletions,
      completionTrend
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/knowledge-stats', (req, res) => {
  try {
    const byTag = queryAll('SELECT tags FROM knowledge');

    const tagCounts = {};
    byTag.forEach(item => {
      if (item.tags) {
        item.tags.split(',').forEach(t => {
          const trimmed = t.trim();
          if (trimmed) {
            tagCounts[trimmed] = (tagCounts[trimmed] || 0) + 1;
          }
        });
      }
    });

    const topTags = Object.entries(tagCounts)
      .map(([tag, count]) => ({ tag, count }))
      .sort((a, b) => b.count - a.count)
      .slice(0, 10);

    const recentKnowledge = queryAll(`
      SELECT * FROM knowledge
      ORDER BY created_at DESC
      LIMIT 5
    `);

    const knowledgeTrend = queryAll(`
      SELECT 
        strftime('%Y-%m', created_at) as month,
        COUNT(*) as count
      FROM knowledge
      WHERE created_at >= DATE('now', '-6 months')
      GROUP BY strftime('%Y-%m', created_at)
      ORDER BY month ASC
    `);

    res.json({
      total: queryOne('SELECT COUNT(*) as count FROM knowledge')?.count || 0,
      topTags,
      recentKnowledge,
      knowledgeTrend
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/export-all', (req, res) => {
  try {
    const knowledge = queryAll('SELECT * FROM knowledge ORDER BY created_at DESC');
    const tasks = queryAll('SELECT * FROM tasks ORDER BY created_at DESC');

    res.json({
      exportDate: new Date().toISOString(),
      version: '1.0',
      knowledge: {
        count: knowledge.length,
        data: knowledge
      },
      tasks: {
        count: tasks.length,
        data: tasks
      }
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.post('/import-all', (req, res) => {
  try {
    const { knowledge, tasks } = req.body;
    let importedKnowledge = 0;
    let importedTasks = 0;

    if (Array.isArray(knowledge)) {
      for (const item of knowledge) {
        if (item.title && item.content) {
          runSql('INSERT INTO knowledge (title, content, tags) VALUES (?, ?, ?)', [
            item.title,
            item.content,
            item.tags || ''
          ]);
          importedKnowledge++;
        }
      }
    }

    if (Array.isArray(tasks)) {
      for (const item of tasks) {
        if (item.title) {
          runSql('INSERT INTO tasks (title, description, priority, status, due_date) VALUES (?, ?, ?, ?, ?)', [
            item.title,
            item.description || '',
            item.priority || 'medium',
            item.status || 'todo',
            item.due_date || null
          ]);
          importedTasks++;
        }
      }
    }

    res.json({
      success: true,
      importedKnowledge,
      importedTasks,
      message: `成功导入 ${importedKnowledge} 条知识和 ${importedTasks} 个任务`
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;