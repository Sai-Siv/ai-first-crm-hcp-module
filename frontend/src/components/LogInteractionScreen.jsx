import React, { useEffect } from 'react'
import { useDispatch } from 'react-redux'
import InteractionForm from './InteractionForm'
import AIAssistant from './AIAssistant'
import { fetchHCPs, fetchProducts } from '../store/interactionSlice'
import './LogInteractionScreen.css'

const LogInteractionScreen = () => {
  const dispatch = useDispatch()

  useEffect(() => {
    dispatch(fetchHCPs())
    dispatch(fetchProducts())
  }, [dispatch])

  return (
    <div className="log-interaction-screen">
      <h1 className="screen-title">Log HCP Interaction</h1>
      <div className="screen-layout">
        <div className="form-panel">
          <InteractionForm />
        </div>
        <div className="chat-panel">
          <AIAssistant />
        </div>
      </div>
    </div>
  )
}

export default LogInteractionScreen
