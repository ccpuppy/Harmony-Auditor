import React, { useState, useEffect } from 'react';
import axios from 'axios';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
} from 'chart.js';
import { Pie, Line, Bar } from 'react-chartjs-2';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

function Analytics() {
  const [overview, setOverview] = useState(null);
  const [taskStats, setTaskStats] = useState(null);
  const [knowledgeStats, setKnowledgeStats] = useState(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [overviewRes, taskRes, knowledgeRes] = await Promise.all([
        axios.get('/api/analytics/overview'),
        axios.get('/api/analytics/task-stats'),
        axios.get('/api/analytics/knowledge-stats')
      ]);
      setOverview(overviewRes.data);
      setTaskStats(taskRes.data);
      setKnowledgeStats(knowledgeRes.data);
    } catch (error) {
      console.error('Failed to fetch analytics data:', error);
    }
  };

  if (!overview || !taskStats || !knowledgeStats) {
    return <div>加载中...</div>;
  }

  const statusChartData = {
    labels: ['待办', '进行中', '已完成'],
    datasets: [{
      data: [taskStats.byStatus.todo, taskStats.byStatus.in_progress, taskStats.byStatus.done],
      backgroundColor: ['#fef3c7', '#dbeafe', '#d1fae5'],
      borderColor: ['#f59e0b', '#3b82f6', '#10b981'],
      borderWidth: 2
    }]
  };

  const priorityChartData = {
    labels: ['高优先级', '中优先级', '低优先级'],
    datasets: [{
      label: '任务数量',
      data: [taskStats.byPriority.high, taskStats.byPriority.medium, taskStats.byPriority.low],
      backgroundColor: ['#fee2e2', '#fef3c7', '#d1fae5'],
      borderColor: ['#ef4444', '#f59e0b', '#10b981'],
      borderWidth: 2
    }]
  };

  const labels = taskStats.recentCompletions.map(item => item.date);
  const completionData = taskStats.recentCompletions.map(item => item.count);
  const last7Days = [];
  for (let i = 6; i >= 0; i--) {
    last7Days.push(
      labels.find(l => l === new Date(Date.now() - i * 86400000).toISOString().split('T')[0]) || 0
    );
  }
  const completionChartData = {
    labels: last7Days.map(d => typeof d === 'string' ? d : ''),
    datasets: [{
      label: '每日完成任务数',
      data: last7Days.map(d => typeof d === 'number' ? d : 0),
      borderColor: '#4f46e5',
      backgroundColor: 'rgba(79, 70, 229, 0.1)',
      fill: true,
      tension: 0.4
    }]
  };

  const tagChartData = {
    labels: knowledgeStats.topTags.slice(0, 5).map(t => t.tag),
    datasets: [{
      data: knowledgeStats.topTags.slice(0, 5).map(t => t.count),
      backgroundColor: ['#c7d2fe', '#a5b4fc', '#818cf8', '#6366f1', '#4f46e5'],
      borderWidth: 0
    }]
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
      legend: {
        position: 'bottom'
      }
    }
  };

  return (
    <div>
      <div className="page-header">
        <h2>📊 数据分析</h2>
        <p>查看您的工作效率报告和数据统计</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-label">总任务数</div>
          <div className="stat-value">{overview.totalTasks}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">已完成</div>
          <div className="stat-value" style={{ color: '#10b981' }}>{overview.completedTasks}</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">完成率</div>
          <div className="stat-value">{overview.completionRate}%</div>
        </div>
        <div className="stat-card">
          <div className="stat-label">知识条目</div>
          <div className="stat-value">{overview.totalKnowledge}</div>
        </div>
      </div>

      <div className="charts-grid">
        <div className="chart-card">
          <h3 className="chart-title">任务状态分布</h3>
          <Pie data={statusChartData} options={chartOptions} />
        </div>

        <div className="chart-card">
          <h3 className="chart-title">任务优先级分布</h3>
          <Bar data={priorityChartData} options={chartOptions} />
        </div>

        <div className="chart-card">
          <h3 className="chart-title">近7天任务完成趋势</h3>
          <Line data={completionChartData} options={chartOptions} />
        </div>

        <div className="chart-card">
          <h3 className="chart-title">知识库标签分布 (Top 5)</h3>
          {knowledgeStats.topTags.length > 0 ? (
            <Pie data={tagChartData} options={chartOptions} />
          ) : (
            <div className="empty-state">
              <p>暂无标签数据</p>
            </div>
          )}
        </div>
      </div>

      {overview.upcomingTasks && overview.upcomingTasks.length > 0 && (
        <div className="card" style={{ marginTop: '20px' }}>
          <div className="card-header">
            <h3 className="card-title">即将到期</h3>
          </div>
          <div className="task-list">
            {overview.upcomingTasks.map(task => (
              <div key={task.id} className="task-item" style={{ padding: '12px 16px' }}>
                <div className="task-info">
                  <div className="task-title">{task.title}</div>
                  <div className="task-meta">
                    <span className={`priority-badge priority-${task.priority}`}>
                      {task.priority === 'high' ? '高' : task.priority === 'medium' ? '中' : '低'}
                    </span>
                    <span>截止: {task.due_date}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default Analytics;