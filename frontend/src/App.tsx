import { useState, useRef, useEffect } from 'react'
import './App.css'

interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  meta?: {
    time_ms?: number;
    sources?: string[];
  }
}

function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 'welcome',
      text: "Hello! I am the GenAI Integrator Engine. Connect me to your enterprise data sources, and I will securely retrieve and synthesize answers. What would you like to know?",
      sender: 'bot'
    }
  ])
  const [inputValue, setInputValue] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async () => {
    if (!inputValue.trim()) return;

    const userMsg: Message = {
      id: Date.now().toString(),
      text: inputValue,
      sender: 'user'
    }

    setMessages(prev => [...prev, userMsg])
    setInputValue('')
    setIsLoading(true)

    try {
      // Assuming backend runs on port 8000
      const res = await fetch('http://localhost:8000/api/v1/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: userMsg.text, document_id: "default" })
      })
      
      const data = await res.json()
      
      const botMsg: Message = {
        id: (Date.now() + 1).toString(),
        text: data.answer,
        sender: 'bot',
        meta: {
          time_ms: data.processing_time_ms,
          sources: data.sources
        }
      }
      setMessages(prev => [...prev, botMsg])
    } catch (error) {
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        text: "Error: Could not connect to the FastAPI backend. Ensure the backend is running.",
        sender: 'bot'
      }])
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <>
      <div className="orb-1"></div>
      <div className="orb-2"></div>
      
      <div className="glass-panel app-container">
        <header className="header">
          <h1><span className="glow-text">GenAI</span> Client Integrator</h1>
          <span className="badge">v2.0 Architecture</span>
        </header>

        <div className="chat-container">
          <div className="messages">
            {messages.map(msg => (
              <div key={msg.id} className={`message ${msg.sender}`}>
                <div className="message-content">{msg.text}</div>
                {msg.meta && (
                  <div className="message-meta">
                    <span>⏱ {msg.meta.time_ms}ms</span>
                    <span>📑 Sources: {msg.meta.sources?.join(', ')}</span>
                  </div>
                )}
              </div>
            ))}
            {isLoading && (
              <div className="message bot">
                <div className="message-content" style={{ opacity: 0.7 }}>
                  <em>Synthesizing context from vector database...</em>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="input-area">
            <div className="input-wrapper">
              <input
                type="text"
                placeholder="Query your enterprise knowledge base..."
                value={inputValue}
                onChange={e => setInputValue(e.target.value)}
                onKeyPress={e => e.key === 'Enter' && handleSend()}
                disabled={isLoading}
              />
              <button onClick={handleSend} disabled={isLoading || !inputValue.trim()}>
                {isLoading ? 'Processing' : 'Send'}
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  )
}

export default App
