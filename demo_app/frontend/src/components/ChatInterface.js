import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import './ChatInterface.css';

const ChatInterface = () => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [threadId, setThreadId] = useState(null);
  const [agentsCreated, setAgentsCreated] = useState(false);
  const [agentsInfo, setAgentsInfo] = useState(null);
  const [isCreatingAgents, setIsCreatingAgents] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    // Check if agents are already created on component mount
    checkAgentsStatus();
  }, []);

  const checkAgentsStatus = async () => {
    try {
      const response = await axios.get('http://localhost:8000/agents/');
      if (response.data.agents && response.data.agents.length > 0) {
        setAgentsCreated(true);
        setAgentsInfo(response.data.agents);
      }
    } catch (error) {
      console.log('Agents not yet created');
    }
  };

  const createAgents = async () => {
    setIsCreatingAgents(true);
    try {
      const response = await axios.post('http://localhost:8000/agents/create');
      setAgentsCreated(true);
      setAgentsInfo(response.data);
      
      // Add system message about agents being created
      const systemMessage = {
        id: Date.now(),
        text: '🤖 Multi-agent system initialized successfully! I now have access to:\n\n• **Northwind Data Agent** - Business data from PDF documents\n• **Compensation Calculator** - Travel compensation calculations\n\nHow can I help you today?',
        sender: 'system',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages(prev => [...prev, systemMessage]);
      
    } catch (error) {
      console.error('Error creating agents:', error);
      const errorMessage = {
        id: Date.now(),
        text: 'Failed to initialize agents. Please try again.',
        sender: 'error',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsCreatingAgents(false);
    }
  };

  const deleteAgents = async () => {
    try {
      await axios.delete('http://localhost:8000/agents/');
      setAgentsCreated(false);
      setAgentsInfo(null);
      setMessages([]);
      setThreadId(null);
      
      const systemMessage = {
        id: Date.now(),
        text: '🗑️ All agents have been deleted. Create new agents to start chatting.',
        sender: 'system',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages([systemMessage]);
      
    } catch (error) {
      console.error('Error deleting agents:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    if (!agentsCreated) {
      const errorMessage = {
        id: Date.now(),
        text: '⚠️ Please create agents first before chatting.',
        sender: 'error',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages(prev => [...prev, errorMessage]);
      return;
    }

    const userMessage = inputMessage.trim();
    setInputMessage('');
    
    // Add user message to chat
    const newUserMessage = {
      id: Date.now(),
      text: userMessage,
      sender: 'user',
      timestamp: new Date().toLocaleTimeString()
    };
    
    setMessages(prev => [...prev, newUserMessage]);
    setIsLoading(true);

    try {
      const response = await axios.post('http://localhost:8000/chat/', {
        message: userMessage,
        thread_id: threadId
      });

      // Add AI response to chat with better formatting
      const aiMessage = {
        id: Date.now() + 1,
        text: response.data.response,
        sender: 'ai',
        timestamp: new Date().toLocaleTimeString(),
        runStatus: response.data.run_status
      };

      setMessages(prev => [...prev, aiMessage]);
      setThreadId(response.data.thread_id);
      
    } catch (error) {
      console.error('Error sending message:', error);
      let errorText = 'Sorry, I encountered an error. Please try again.';
      
      if (error.response?.data?.detail) {
        errorText = error.response.data.detail;
      }
      
      const errorMessage = {
        id: Date.now() + 1,
        text: errorText,
        sender: 'error',
        timestamp: new Date().toLocaleTimeString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = async () => {
    if (threadId) {
      try {
        await axios.delete(`http://localhost:8000/chat/${threadId}`);
      } catch (error) {
        console.error('Error clearing thread:', error);
      }
    }
    setMessages([]);
    setThreadId(null);
  };

  const formatMessage = (text) => {
    // Better markdown rendering - convert to HTML properly
    let formatted = text
      // Handle bold text
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      // Handle italic text
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      // Handle headers
      .replace(/^### (.*$)/gm, '<h3>$1</h3>')
      .replace(/^## (.*$)/gm, '<h2>$1</h2>')
      .replace(/^# (.*$)/gm, '<h1>$1</h1>')
      // Handle bullet points
      .replace(/^- (.*$)/gm, '• $1')
      .replace(/^\* (.*$)/gm, '• $1')
      // Handle numbered lists
      .replace(/^(\d+)\. (.*$)/gm, '$1. $2')
      // Convert line breaks
      .split('\n').map(line => {
        if (line.trim() === '') return '<br/>';
        if (line.trim().startsWith('•')) {
          return '<div style="margin-left: 20px; margin-bottom: 5px;">' + line + '</div>';
        }
        if (/^\d+\./.test(line.trim())) {
          return '<div style="margin-left: 20px; margin-bottom: 5px;">' + line + '</div>';
        }
        return '<div style="margin-bottom: 8px;">' + line + '</div>';
      }).join('')
      // Clean up multiple br tags
      .replace(/(<br\/>\s*){3,}/g, '<br/><br/>');
    
    return formatted;
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h1>Business Multi-Agent Assistant</h1>
        <div className="header-controls">
          {!agentsCreated ? (
            <button 
              onClick={createAgents} 
              className="create-agents-button"
              disabled={isCreatingAgents}
            >
              {isCreatingAgents ? 'Creating Agents...' : 'Create Agents'}
            </button>
          ) : (
            <div className="agent-controls">
              <span className="agents-status">✅ Agents Active</span>
              <button onClick={deleteAgents} className="delete-agents-button">
                Delete Agents
              </button>
              <button onClick={clearChat} className="clear-button">
                Clear Chat
              </button>
            </div>
          )}
        </div>
      </div>

      {agentsCreated && agentsInfo && (
        <div className="agents-info">
          <div className="agents-summary">
            <h3>🤖 Active Agents:</h3>
            <div className="agent-list">
              <span className="agent-badge">📊 Northwind Data</span>
              <span className="agent-badge">💰 Compensation Calculator</span>
              <span className="agent-badge">🎯 Orchestrator</span>
            </div>
          </div>
        </div>
      )}
      
      <div className="chat-messages">
        {messages.length === 0 && !agentsCreated && (
          <div className="welcome-message">
            <h2>Welcome to the Business Assistant! 👋</h2>
            <p>Please create the multi-agent system first to get started.</p>
            <ul>
              <li><strong>Northwind Data Agent:</strong> Search business data from PDF documents</li>
              <li><strong>Compensation Calculator:</strong> Calculate travel compensation</li>
              <li><strong>Orchestrator:</strong> Coordinate between agents</li>
            </ul>
          </div>
        )}

        {messages.length === 0 && agentsCreated && (
          <div className="welcome-message">
            <h2>Ready to Help! 🚀</h2>
            <p>Ask me about:</p>
            <ul>
              <li>Northwind company policies and benefits</li>
              <li>Employee compensation and procedures</li>
              <li>Travel compensation calculations</li>
              <li>Business processes and guidelines</li>
            </ul>
          </div>
        )}
        
        {messages.map((message) => (
          <div key={message.id} className={`message ${message.sender}`}>
            <div className="message-content">
              <div 
                className="message-text"
                dangerouslySetInnerHTML={{ __html: formatMessage(message.text) }}
              />
              <div className="message-time">{message.timestamp}</div>
              {message.runStatus && (
                <div className="run-status">Status: {message.runStatus}</div>
              )}
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="message ai">
            <div className="message-content">
              <div className="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
              <div className="typing-text">Coordinating with specialists...</div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>
      
      <div className="chat-input">
        <div className="input-container">
          <textarea
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyDown={handleKeyPress}
            placeholder={agentsCreated ? "Ask about Northwind benefits, policies, or travel compensation..." : "Please create agents first..."}
            rows="1"
            disabled={isLoading || !agentsCreated}
          />
          <button 
            onClick={sendMessage} 
            disabled={!inputMessage.trim() || isLoading || !agentsCreated}
            className="send-button"
          >
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path 
                d="M22 2L11 13" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
              <path 
                d="M22 2L15 22L11 13L2 9L22 2Z" 
                stroke="currentColor" 
                strokeWidth="2" 
                strokeLinecap="round" 
                strokeLinejoin="round"
              />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;