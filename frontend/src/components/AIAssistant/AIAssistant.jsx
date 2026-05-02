import React, { useState, useEffect } from 'react';
import axios from 'axios';

function AIAssistant() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [agents, setAgents] = useState([]);
  const [persona, setPersona] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [learningContent, setLearningContent] = useState(null);
  const [showLearnModal, setShowLearnModal] = useState(false);

  useEffect(() => {
    fetchSuggestions();
    fetchAgents();
    fetchPersona();
    setMessages([{
      id: 1,
      role: 'assistant',
      content: '您好！我是AI助手团队🏆\n\n我们有4位专家：\n⏰ 时间管理顾问 - 帮您优化时间安排\n📋 项目管理顾问 - 帮您管理任务和项目\n📚 知识管理专家 - 帮您整理知识\n🚀 效率优化专家 - 帮您提升工作效率\n\n有什么可以帮助您的吗？'
    }]);
  }, []);

  const fetchSuggestions = async () => {
    try {
      const response = await axios.get('/api/ai/suggestions');
      setSuggestions(response.data.suggestions);
    } catch (error) {
      console.error('Failed to fetch suggestions:', error);
    }
  };

  const fetchAgents = async () => {
    try {
      const response = await axios.get('/api/ai/agents');
      setAgents(response.data.agents);
    } catch (error) {
      console.error('Failed to fetch agents:', error);
    }
  };

  const fetchPersona = async () => {
    try {
      const response = await axios.get('/api/ai/personalized');
      setPersona(response.data);
    } catch (error) {
      console.error('Failed to fetch persona:', error);
    }
  };

  const handleSend = async () => {
    if (!inputValue.trim()) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputValue
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await axios.post('/api/ai/ask', { question: inputValue });
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.data.response,
        agents: response.data.agents,
        sources: response.data.sources,
        isCollaborative: response.data.isCollaborative,
        suggestion: response.data.suggestion
      };
      setMessages(prev => [...prev, assistantMessage]);
      fetchSuggestions();
      fetchPersona();
    } catch (error) {
      console.error('Failed to get AI response:', error);
      setMessages(prev => [...prev, {
        id: Date.now() + 1,
        role: 'assistant',
        content: '抱歉，我遇到了一些问题，请稍后再试。'
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleLearn = async (suggestion) => {
    setLearningContent(suggestion);
    setShowLearnModal(true);
  };

  const handleConfirmLearn = async () => {
    try {
      await axios.post('/api/ai/learn', learningContent);
      setShowLearnModal(false);
      setLearningContent(null);
      fetchSuggestions();
      fetchPersona();
      const successMsg = {
        id: Date.now(),
        role: 'assistant',
        content: '太棒了！我已经学习了这个新知识！'
      };
      setMessages(prev => [...prev, successMsg]);
    } catch (error) {
      console.error('Failed to learn:', error);
    }
  };

  const handleAutoLearn = async (suggestion) => {
    try {
      await axios.post('/api/ai/learn', suggestion);
      fetchSuggestions();
      fetchPersona();
      setMessages(prev => [...prev, {
        id: Date.now(),
        role: 'assistant',
        content: `✅ 已自动学习：「${suggestion.title}」`
      }]);
    } catch (error) {
      console.error('Failed to auto-learn:', error);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const getSuggestionIcon = (type) => {
    switch (type) {
      case 'warning': return '⚠️';
      case 'tip': return '💡';
      case 'success': return '🎉';
      case 'info': return 'ℹ️';
      default: return '📌';
    }
  };

  const getAgentColor = (agentId) => {
    const colors = {
      time: '#3b82f6',
      project: '#8b5cf6',
      knowledge: '#10b981',
      efficiency: '#f59e0b'
    };
    return colors[agentId] || '#6b7280';
  };

  const getAgentIcon = (agentId) => {
    const icons = {
      time: '⏰',
      project: '📋',
      knowledge: '📚',
      efficiency: '🚀'
    };
    return icons[agentId] || '🤖';
  };

  return (
    <div>
      <div className="page-header">
        <h2>🤖 AI 专家团队</h2>
        <p>4位专家协作，为您提供全方位职场建议</p>
      </div>

      {persona && (
        <div style={{
          display: 'flex',
          gap: '16px',
          padding: '16px',
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          borderRadius: '12px',
          marginBottom: '20px',
          color: 'white'
        }}>
          <div style={{ textAlign: 'center', padding: '12px 20px', background: 'rgba(255,255,255,0.2)', borderRadius: '8px' }}>
            <div style={{ fontSize: '2rem', fontWeight: 'bold' }}>{persona.persona}</div>
            <div style={{ fontSize: '0.875rem', opacity: 0.9 }}>您的角色</div>
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ marginBottom: '8px' }}>
              <span>任务完成率: </span>
              <strong>{persona.completionRate}%</strong>
              <span style={{ marginLeft: '16px' }}>已完成: {persona.completedTasks}/{persona.totalTasks}</span>
            </div>
            <div style={{ fontSize: '0.875rem', opacity: 0.9 }}>
              {persona.recommendations.slice(0, 2).map((rec, idx) => (
                <div key={idx} style={{ marginTop: '4px' }}>💡 {rec.message}</div>
              ))}
            </div>
          </div>
        </div>
      )}

      <div className="grid-2col">
        <div className="card">
          <div className="card-header">
            <h3 className="card-title">💬 智能问答</h3>
            <div style={{ display: 'flex', gap: '4px' }}>
              {agents.map(agent => (
                <span
                  key={agent.id}
                  style={{
                    fontSize: '1.2rem',
                    cursor: 'help',
                    opacity: 0.7
                  }}
                  title={agent.name}
                >
                  {agent.icon}
                </span>
              ))}
            </div>
          </div>
          <div className="chat-container">
            <div className="chat-messages">
              {messages.map(msg => (
                <div key={msg.id} className={`chat-message ${msg.role}`}>
                  <div className="chat-message-avatar">
                    {msg.role === 'user' ? 'U' : 'AI'}
                  </div>
                  <div className="chat-message-content">
                    {msg.agents && msg.agents.length > 0 && (
                      <div style={{ display: 'flex', gap: '8px', marginBottom: '8px' }}>
                        {msg.agents.map((agent, idx) => (
                          <span
                            key={idx}
                            style={{
                              fontSize: '0.75rem',
                              padding: '2px 8px',
                              background: getAgentColor(agent.agentId),
                              color: 'white',
                              borderRadius: '12px'
                            }}
                          >
                            {agent.agentIcon} {agent.agentName}
                          </span>
                        ))}
                      </div>
                    )}
                    <p style={{ whiteSpace: 'pre-wrap' }}>{msg.content}</p>
                    {msg.sources && msg.sources.length > 0 && (
                      <p style={{ fontSize: '0.75rem', marginTop: '8px', opacity: 0.8 }}>
                        📖 来源: {msg.sources.map(s => s.title).join(', ')}
                      </p>
                    )}
                    {msg.suggestion && (
                      <p style={{ fontSize: '0.75rem', marginTop: '8px', color: '#10b981' }}>
                        🤝 {msg.suggestion.message}
                      </p>
                    )}
                    {msg.suggestion && msg.suggestion.type === 'learn' && (
                      <div style={{
                        marginTop: '12px',
                        padding: '12px',
                        background: '#f0f9ff',
                        borderRadius: '8px',
                        border: '1px dashed #3b82f6'
                      }}>
                        <p style={{ margin: '0 0 8px 0', fontWeight: '600' }}>
                          📚 我可以学习这个新知识！
                        </p>
                        <div style={{ display: 'flex', gap: '8px' }}>
                          <button
                            className="btn btn-sm btn-primary"
                            onClick={() => handleLearn(msg.suggestion)}
                          >
                            编辑后学习
                          </button>
                          <button
                            className="btn btn-sm btn-success"
                            onClick={() => handleAutoLearn(msg.suggestion)}
                          >
                            🚀 一键自动学习
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              {isLoading && (
                <div className="chat-message assistant">
                  <div className="chat-message-avatar">AI</div>
                  <div className="chat-message-content">
                    <p>思考中...</p>
                  </div>
                </div>
              )}
            </div>
            <div className="chat-input-container">
              <input
                type="text"
                className="chat-input"
                placeholder="输入您的问题..."
                value={inputValue}
                onChange={e => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                disabled={isLoading}
              />
              <button
                className="btn btn-primary"
                onClick={handleSend}
                disabled={isLoading || !inputValue.trim()}
              >
                发送
              </button>
            </div>
          </div>
        </div>

        <div>
          <div className="card" style={{ marginBottom: '16px' }}>
            <div className="card-header">
              <h3 className="card-title">� 专家团队</h3>
            </div>
            <div style={{ padding: '12px' }}>
              {agents.map(agent => (
                <div
                  key={agent.id}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '12px',
                    padding: '8px',
                    marginBottom: '8px',
                    background: `${agent.color}15`,
                    borderRadius: '8px',
                    borderLeft: `4px solid ${agent.color}`
                  }}
                >
                  <span style={{ fontSize: '1.5rem' }}>{agent.icon}</span>
                  <div>
                    <div style={{ fontWeight: '600' }}>{agent.name}</div>
                    <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>
                      专长: {agent.specialty.slice(0, 3).join(', ')}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h3 className="card-title">�💡 智能建议</h3>
              <button className="btn btn-sm btn-secondary" onClick={fetchSuggestions}>
                🔄 刷新
              </button>
            </div>
            {suggestions.length === 0 ? (
              <div className="empty-state">
                <p>暂无建议</p>
              </div>
            ) : (
              <div className="suggestions-list">
                {suggestions.map((suggestion, index) => (
                  <div key={index} className={`suggestion-item ${suggestion.type}`}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{ fontSize: '1.2rem' }}>{getAgentIcon(suggestion.agent)}</span>
                      <span className="suggestion-icon">{getSuggestionIcon(suggestion.type)}</span>
                      <p className="suggestion-message">{suggestion.message}</p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {showLearnModal && learningContent && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: 'white',
            padding: '24px',
            borderRadius: '12px',
            maxWidth: '500px',
            width: '90%'
          }}>
            <h3 style={{ margin: '0 0 16px 0' }}>📚 学习新知识</h3>
            <div style={{ marginBottom: '16px' }}>
              <label style={{ display: 'block', marginBottom: '4px', fontWeight: '600' }}>标题</label>
              <input
                type="text"
                style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                value={learningContent.title}
                onChange={e => setLearningContent({ ...learningContent, title: e.target.value })}
              />
            </div>
            <div style={{ marginBottom: '16px' }}>
              <label style={{ display: 'block', marginBottom: '4px', fontWeight: '600' }}>内容</label>
              <textarea
                style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px', minHeight: '100px' }}
                value={learningContent.content}
                onChange={e => setLearningContent({ ...learningContent, content: e.target.value })}
              />
            </div>
            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', marginBottom: '4px', fontWeight: '600' }}>标签</label>
              <input
                type="text"
                style={{ width: '100%', padding: '8px', border: '1px solid #ddd', borderRadius: '4px' }}
                value={learningContent.tags}
                onChange={e => setLearningContent({ ...learningContent, tags: e.target.value })}
              />
            </div>
            <div style={{ display: 'flex', gap: '12px', justifyContent: 'flex-end' }}>
              <button
                className="btn btn-secondary"
                onClick={() => setShowLearnModal(false)}
              >
                取消
              </button>
              <button
                className="btn btn-primary"
                onClick={handleConfirmLearn}
              >
                确认学习
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default AIAssistant;