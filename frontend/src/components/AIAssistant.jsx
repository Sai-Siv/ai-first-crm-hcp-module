import React, { useState, useRef, useEffect } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import { sendMessage, addUserMessage } from '../store/chatSlice'
import { populateFormFromAI, setAISuggestedFollowups } from '../store/interactionSlice'
import { BsRobot } from 'react-icons/bs'
import { FiSend } from 'react-icons/fi'
import './AIAssistant.css'

const formatMessage = (text) => {
  // Convert **bold** to <strong>
  const parts = text.split(/(\*\*[^*]+\*\*)/g)
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i}>{part.slice(2, -2)}</strong>
    }
    return part
  })
}

const AIAssistant = () => {
  const dispatch = useDispatch()
  const { messages, loading } = useSelector(s => s.chat)
  const [input, setInput] = useState('')
  const chatEndRef = useRef(null)

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || loading) return
    const userMsg = input.trim()
    setInput('')
    dispatch(addUserMessage(userMsg))

    const history = messages.map(m => ({ role: m.role, content: m.content }))

    const result = await dispatch(sendMessage({ message: userMsg, history }))

    if (result.payload?.interaction_data) {
      const data = result.payload.interaction_data
      if (result.payload.action === 'summarized' || result.payload.action === 'logged') {
        dispatch(populateFormFromAI(data))
      }
      if (data.follow_ups) {
        dispatch(setAISuggestedFollowups(data.follow_ups))
      }
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="ai-assistant">
      <div className="ai-header">
        <div className="ai-header-icon">
          <BsRobot size={18} />
        </div>
        <div>
          <h3 className="ai-title">AI Assistant</h3>
          <p className="ai-subtitle">Log interaction via chat</p>
        </div>
      </div>

      <div className="ai-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`ai-msg ${msg.role}`}>
            <div className={`msg-bubble ${msg.role}`}>
              {formatMessage(msg.content)}
            </div>
          </div>
        ))}
        {loading && (
          <div className="ai-msg assistant">
            <div className="msg-bubble assistant typing">
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="dot"></span>
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      <div className="ai-input-area">
        <input
          type="text"
          className="ai-input"
          placeholder="Describe interaction..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={loading}
        />
        <button className="ai-send-btn" onClick={handleSend} disabled={loading || !input.trim()}>
          <span className="send-icon-triangle">▲</span> Log
        </button>
      </div>
    </div>
  )
}

export default AIAssistant
