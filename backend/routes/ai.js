const express = require('express');
const router = express.Router();
const { queryAll, queryOne, runSql } = require('../models/init');

const AGENTS = {
  time: {
    name: '时间管理顾问',
    icon: '⏰',
    specialty: ['时间管理', '番茄工作法', '日程安排', '效率提升', '专注力'],
    color: '#3b82f6'
  },
  project: {
    name: '项目管理顾问',
    icon: '📋',
    specialty: ['项目管理', '任务分解', '进度跟踪', '团队协作', '里程碑'],
    color: '#8b5cf6'
  },
  knowledge: {
    name: '知识管理专家',
    icon: '📚',
    specialty: ['知识整理', '信息检索', '标签分类', '知识沉淀', '文档管理'],
    color: '#10b981'
  },
  efficiency: {
    name: '效率优化专家',
    icon: '🚀',
    specialty: ['工作效率', '流程优化', '工具推荐', '习惯养成', '生产力'],
    color: '#f59e0b'
  }
};

function findRelevantAgents(question, knowledgeItems) {
  const questionLower = question.toLowerCase();
  const words = questionLower.split(/\s+/).filter(w => w.length > 1);
  const agentScores = {};

  for (const [agentId, agent] of Object.entries(AGENTS)) {
    let score = 0;
    for (const specialty of agent.specialty) {
      if (questionLower.includes(specialty.toLowerCase())) {
        score += 5;
      }
      for (const word of words) {
        if (specialty.toLowerCase().includes(word)) {
          score += 2;
        }
      }
    }
    if (score > 0) {
      agentScores[agentId] = score;
    }
  }

  const sortedAgents = Object.entries(agentScores)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 3)
    .map(([id]) => id);

  if (sortedAgents.length === 0) {
    return Object.keys(AGENTS);
  }
  return sortedAgents;
}

function generateAgentResponse(agentId, question, knowledgeItems) {
  const agent = AGENTS[agentId];
  const questionLower = question.toLowerCase();

  let bestMatch = null;
  let bestScore = 0;

  for (const item of knowledgeItems) {
    const contentLower = item.content.toLowerCase();
    const tagsLower = (item.tags || '').toLowerCase();
    let score = 0;

    for (const specialty of agent.specialty) {
      if (contentLower.includes(specialty.toLowerCase()) || tagsLower.includes(specialty.toLowerCase())) {
        score += 2;
      }
    }

    for (const word of questionLower.split(/\s+/).filter(w => w.length > 1)) {
      if (item.title.toLowerCase().includes(word)) score += 3;
      if (contentLower.includes(word)) score += 1;
    }

    if (score > bestScore) {
      bestScore = score;
      bestMatch = item;
    }
  }

  const baseResponses = {
    time: {
      intro: '作为您的时间管理顾问，我来帮您分析这个问题。',
      tips: [
        '尝试使用番茄工作法：工作25分钟，休息5分钟',
        '建议使用时间块（Time Blocking）来安排您的一天',
        '设置明确的任务截止时间可以帮助提高专注度'
      ]
    },
    project: {
      intro: '作为您的项目管理顾问，我来为您解答。',
      tips: [
        '将大任务分解为小步骤，更容易执行和追踪',
        '建议使用看板（Kanban）来可视化任务进度',
        '定期回顾项目状态，及时调整计划'
      ]
    },
    knowledge: {
      intro: '作为知识管理专家，我建议您：',
      tips: [
        '建立清晰的标签系统，便于快速检索',
        '定期整理和回顾您的知识库',
        '将相关知识进行关联，形成知识网络'
      ]
    },
    efficiency: {
      intro: '作为效率优化专家，我的建议是：',
      tips: [
        '识别您的工作黄金时间，在最高效的时段处理最难的任务',
        '减少干扰和打断，保持专注',
        '善用工具自动化重复性工作'
      ]
    }
  };

  const response = baseResponses[agentId];

  if (bestMatch && bestScore > 3) {
    return {
      agentId,
      agentName: agent.name,
      agentIcon: agent.icon,
      agentColor: agent.color,
      response: `${response.intro}\n\n我找到了一个相关的知识：「${bestMatch.title}」\n\n内容：${bestMatch.content}\n\n💡 ${response.tips[Math.floor(Math.random() * response.tips.length)]}`,
      source: { title: bestMatch.title, id: bestMatch.id }
    };
  }

  return {
    agentId,
    agentName: agent.name,
    agentIcon: agent.icon,
    agentColor: agent.color,
    response: `${response.intro}\n\n💡 ${response.tips[Math.floor(Math.random() * response.tips.length)]}`,
    source: null
  };
}

function generateCollaborativeResponse(question, knowledgeItems) {
  const relevantAgents = findRelevantAgents(question, knowledgeItems);
  const responses = [];

  for (const agentId of relevantAgents) {
    responses.push(generateAgentResponse(agentId, question, knowledgeItems));
  }

  const combinedResponse = responses.map(r =>
    `${r.agentIcon} ${r.agentName}：\n${r.response}`
  ).join('\n\n---\n\n');

  const allSources = responses.filter(r => r.source).map(r => r.source);

  return {
    isCollaborative: relevantAgents.length > 1,
    agents: responses.map(r => ({
      agentId: r.agentId,
      agentName: r.agentName,
      agentIcon: r.agentIcon,
      agentColor: r.agentColor
    })),
    response: combinedResponse,
    sources: allSources,
    suggestion: relevantAgents.length >= 2 ? {
      type: 'collaborative',
      message: `${responses.length}位专家协作回答了您的问题`
    } : null
  };
}

router.post('/ask', (req, res) => {
  try {
    const { question } = req.body;
    if (!question) {
      return res.status(400).json({ error: 'Question is required' });
    }

    const knowledgeItems = queryAll('SELECT id, title, content, tags FROM knowledge');
    const result = generateCollaborativeResponse(question, knowledgeItems);

    runSql('INSERT INTO chat_history (question, answer) VALUES (?, ?)', [
      question,
      result.response
    ]);

    res.json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.post('/learn', (req, res) => {
  try {
    const { title, content, tags } = req.body;
    if (!title || !content) {
      return res.status(400).json({ error: 'Title and content are required' });
    }

    const result = runSql('INSERT INTO knowledge (title, content, tags) VALUES (?, ?, ?)', [
      title,
      content,
      tags || '新添加'
    ]);

    res.json({
      success: true,
      id: result.lastInsertRowid,
      message: '新知识已添加到知识库！'
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/agents', (req, res) => {
  const agentsList = Object.entries(AGENTS).map(([id, agent]) => ({
    id,
    ...agent
  }));
  res.json({ agents: agentsList });
});

router.get('/history', (req, res) => {
  try {
    const history = queryAll('SELECT * FROM chat_history ORDER BY created_at DESC LIMIT 50');
    res.json({ history });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/suggestions', (req, res) => {
  try {
    const totalTasks = queryOne('SELECT COUNT(*) as count FROM tasks')?.count || 0;
    const completedTasks = queryOne('SELECT COUNT(*) as count FROM tasks WHERE status = ?', ['done'])?.count || 0;
    const overdueTasks = queryOne(`
      SELECT COUNT(*) as count FROM tasks
      WHERE due_date < DATE('now') AND status != 'done'
    `)?.count || 0;
    const totalKnowledge = queryOne('SELECT COUNT(*) as count FROM knowledge')?.count || 0;

    const suggestions = [];

    if (overdueTasks > 0) {
      suggestions.push({
        type: 'warning',
        agent: 'project',
        message: `您有 ${overdueTasks} 个已过期的任务，请尽快处理！`,
        action: 'task'
      });
    }

    if (totalKnowledge < 5) {
      suggestions.push({
        type: 'tip',
        agent: 'knowledge',
        message: '知识库内容较少，建议添加更多知识条目！',
        action: 'learn'
      });
    }

    if (totalTasks > 0 && completedTasks / totalTasks > 0.5) {
      suggestions.push({
        type: 'success',
        agent: 'efficiency',
        message: `您的任务完成率很棒！继续保持！`,
        action: null
      });
    }

    const upcomingTasks = queryOne(`
      SELECT COUNT(*) as count FROM tasks
      WHERE due_date BETWEEN DATE('now') AND DATE('now', '+3 days') AND status != 'done'
    `)?.count || 0;

    if (upcomingTasks > 0) {
      suggestions.push({
        type: 'info',
        agent: 'time',
        message: `未来3天内有 ${upcomingTasks} 个任务到期，请注意时间安排。`,
        action: 'time'
      });
    }

    suggestions.push({
      type: 'tip',
      agent: 'efficiency',
      message: '尝试在最高效的时段处理最难的工作。',
      action: null
    });

    res.json({ suggestions });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

router.get('/personalized', (req, res) => {
  try {
    const totalTasks = queryOne('SELECT COUNT(*) as count FROM tasks')?.count || 0;
    const completedTasks = queryOne('SELECT COUNT(*) as count FROM tasks WHERE status = ?', ['done'])?.count || 0;
    const highPriorityTasks = queryOne('SELECT COUNT(*) as count FROM tasks WHERE priority = ? AND status != ?', ['high', 'done'])?.count || 0;
    const totalKnowledge = queryOne('SELECT COUNT(*) as count FROM knowledge')?.count || 0;

    const completionRate = totalTasks > 0 ? completedTasks / totalTasks : 0;

    let persona = '新手';
    let recommendations = [];

    if (completionRate > 0.8 && totalTasks > 10) {
      persona = '高效达人';
      recommendations = [
        { type: 'challenge', message: '您已完成大量任务，尝试挑战更复杂的目标！' },
        { type: 'knowledge', message: '建议整理您的经验成知识库，帮助他人。' }
      ];
    } else if (completionRate > 0.5) {
      persona = '稳定前进';
      recommendations = [
        { type: 'focus', message: '保持当前节奏，专注完成高优先级任务。' },
        { type: 'review', message: '建议每周回顾一次任务完成情况。' }
      ];
    } else if (totalTasks > 0) {
      persona = '起步中';
      recommendations = [
        { type: 'start', message: '从一个小任务开始，逐步建立节奏。' },
        { type: 'simplify', message: '将大任务拆分为简单的小步骤。' }
      ];
    }

    if (highPriorityTasks > 3) {
      recommendations.push({
        type: 'priority',
        message: `您有 ${highPriorityTasks} 个高优先级任务，集中处理它们。`
      });
    }

    if (totalKnowledge < totalTasks) {
      recommendations.push({
        type: 'balance',
        message: '建议知识库和任务管理保持平衡发展。'
      });
    }

    res.json({
      persona,
      completionRate: Math.round(completionRate * 100),
      totalTasks,
      completedTasks,
      totalKnowledge,
      recommendations
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

module.exports = router;