import React, { useState } from 'react'
import { useSelector, useDispatch } from 'react-redux'
import {
  updateForm, resetForm, submitInteraction,
  addMaterial, removeMaterial, addSample, removeSample,
  setAISuggestedFollowups
} from '../store/interactionSlice'
import { FiSearch, FiCalendar, FiClock, FiChevronDown, FiMic, FiPlus, FiX } from 'react-icons/fi'
import { BsEmojiSmile, BsEmojiNeutral, BsEmojiFrown } from 'react-icons/bs'
import './InteractionForm.css'

const INTERACTION_TYPES = ['Meeting', 'Call', 'Email', 'Conference', 'Lunch', 'Video Call']

const InteractionForm = () => {
  const dispatch = useDispatch()
  const { form, hcps, products, loading, submitSuccess, aiSuggestedFollowups } = useSelector(s => s.interaction)
  const [materialSearch, setMaterialSearch] = useState('')
  const [showMaterialSearch, setShowMaterialSearch] = useState(false)
  const [sampleName, setSampleName] = useState('')
  const [showTypeDropdown, setShowTypeDropdown] = useState(false)

  const handleChange = (field, value) => {
    dispatch(updateForm({ field, value }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    dispatch(submitInteraction(form))
  }

  const handleAddMaterial = (product) => {
    dispatch(addMaterial({ material_name: product.name, material_type: product.category || '' }))
    setMaterialSearch('')
    setShowMaterialSearch(false)
  }

  const handleAddSample = () => {
    if (sampleName.trim()) {
      dispatch(addSample({ sample_name: sampleName.trim(), quantity: 1 }))
      setSampleName('')
    }
  }

  const filteredProducts = products.filter(p =>
    p.name.toLowerCase().includes(materialSearch.toLowerCase())
  )

  const suggestedFollowups = aiSuggestedFollowups.length > 0 ? aiSuggestedFollowups : [
    'Schedule follow-up meeting in 2 weeks',
    'Send OncoBoost Phase III PDF',
    'Add Dr. Sharma to advisory board invite list',
  ]

  if (submitSuccess) {
    return (
      <div className="form-section success-message">
        <h3>✓ Interaction Logged Successfully!</h3>
        <p>The interaction has been saved to the database.</p>
        <button className="btn-primary" onClick={() => dispatch(resetForm())}>Log Another Interaction</button>
      </div>
    )
  }

  return (
    <form className="interaction-form" onSubmit={handleSubmit}>
      {/* Interaction Details Section */}
      <div className="form-section">
        <h3 className="section-title">Interaction Details</h3>

        <div className="form-row two-col">
          <div className="form-group">
            <label className="form-label">HCP Name</label>
            <div className="input-with-icon">
              <input
                type="text"
                className="form-input"
                placeholder="Enter HCP name..."
                value={form.hcp_name}
                onChange={(e) => handleChange('hcp_name', e.target.value)}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Interaction Type</label>
            <div className="select-wrapper" onClick={() => setShowTypeDropdown(!showTypeDropdown)}>
              <div className="form-select">
                <span>{form.interaction_type}</span>
                <FiChevronDown className="select-icon" />
              </div>
              {showTypeDropdown && (
                <div className="dropdown-list">
                  {INTERACTION_TYPES.map(t => (
                    <div
                      key={t}
                      className={`dropdown-item ${form.interaction_type === t ? 'active' : ''}`}
                      onMouseDown={() => { handleChange('interaction_type', t); setShowTypeDropdown(false) }}
                    >
                      {t}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="form-row two-col">
          <div className="form-group">
            <label className="form-label">Date</label>
            <div className="input-with-icon">
              <input
                type="date"
                className="form-input"
                value={form.interaction_date}
                onChange={(e) => handleChange('interaction_date', e.target.value)}
              />
            </div>
          </div>
          <div className="form-group">
            <label className="form-label">Time</label>
            <div className="input-with-icon">
              <input
                type="time"
                className="form-input"
                value={form.interaction_time}
                onChange={(e) => handleChange('interaction_time', e.target.value)}
              />
            </div>
          </div>
        </div>

        <div className="form-group">
          <label className="form-label">Attendees</label>
          <input
            type="text"
            className="form-input"
            placeholder="Enter names or search..."
            value={form.attendees}
            onChange={(e) => handleChange('attendees', e.target.value)}
          />
        </div>

        <div className="form-group">
          <label className="form-label">Topics Discussed</label>
          <div className="textarea-wrapper">
            <textarea
              className="form-textarea"
              placeholder="Enter key discussion points..."
              rows={3}
              value={form.topics_discussed}
              onChange={(e) => handleChange('topics_discussed', e.target.value)}
            />
            <FiMic className="textarea-mic-icon" />
          </div>
          <button type="button" className="btn-voice">
            <span className="sparkle-icon">✨</span> Summarize from Voice Note (Requires Consent)
          </button>
        </div>
      </div>

      {/* Materials / Samples Section */}
      <div className="form-section">
        <h3 className="section-title">Materials Shared / Samples Distributed</h3>

        <div className="sub-section">
          <div className="sub-section-header">
            <span className="sub-label">Materials Shared</span>
            <button
              type="button"
              className="btn-search-add"
              onClick={() => setShowMaterialSearch(!showMaterialSearch)}
            >
              <FiSearch size={14} /> Search/Add
            </button>
          </div>
          {showMaterialSearch && (
            <div className="material-search-box">
              <input
                type="text"
                className="form-input"
                placeholder="Search products..."
                value={materialSearch}
                onChange={(e) => setMaterialSearch(e.target.value)}
                autoFocus
              />
              {filteredProducts.length > 0 && (
                <div className="dropdown-list static">
                  {filteredProducts.map(p => (
                    <div key={p.id} className="dropdown-item" onClick={() => handleAddMaterial(p)}>
                      {p.name} <span className="dropdown-item-sub">({p.category})</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
          {form.materials.length === 0 ? (
            <p className="empty-text">No materials added.</p>
          ) : (
            <div className="tag-list">
              {form.materials.map((m, i) => (
                <span key={i} className="tag">
                  {m.material_name}
                  <FiX className="tag-remove" onClick={() => dispatch(removeMaterial(i))} />
                </span>
              ))}
            </div>
          )}
        </div>

        <div className="sub-section">
          <div className="sub-section-header">
            <span className="sub-label">Samples Distributed</span>
            <button type="button" className="btn-search-add" onClick={handleAddSample}>
              <FiPlus size={14} /> Add Sample
            </button>
          </div>
          {form.samples.length > 0 ? (
            <div className="tag-list">
              {form.samples.map((s, i) => (
                <span key={i} className="tag">
                  {s.sample_name} (×{s.quantity})
                  <FiX className="tag-remove" onClick={() => dispatch(removeSample(i))} />
                </span>
              ))}
            </div>
          ) : (
            <>
              <input
                type="text"
                className="form-input sample-input"
                placeholder="Enter sample name..."
                value={sampleName}
                onChange={(e) => setSampleName(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), handleAddSample())}
              />
              <p className="empty-text">No samples added.</p>
            </>
          )}
        </div>
      </div>

      {/* Sentiment Section */}
      <div className="form-section">
        <h3 className="section-title">Observed/Inferred HCP Sentiment</h3>
        <div className="sentiment-options">
          <label className={`sentiment-option ${form.sentiment === 'positive' ? 'selected positive' : ''}`}>
            <input
              type="radio"
              name="sentiment"
              value="positive"
              checked={form.sentiment === 'positive'}
              onChange={() => handleChange('sentiment', 'positive')}
            />
            <BsEmojiSmile className="sentiment-icon positive-icon" />
            <span>Positive</span>
          </label>
          <label className={`sentiment-option ${form.sentiment === 'neutral' ? 'selected neutral' : ''}`}>
            <input
              type="radio"
              name="sentiment"
              value="neutral"
              checked={form.sentiment === 'neutral'}
              onChange={() => handleChange('sentiment', 'neutral')}
            />
            <BsEmojiNeutral className="sentiment-icon neutral-icon" />
            <span>Neutral</span>
          </label>
          <label className={`sentiment-option ${form.sentiment === 'negative' ? 'selected negative' : ''}`}>
            <input
              type="radio"
              name="sentiment"
              value="negative"
              checked={form.sentiment === 'negative'}
              onChange={() => handleChange('sentiment', 'negative')}
            />
            <BsEmojiFrown className="sentiment-icon negative-icon" />
            <span>Negative</span>
          </label>
        </div>
      </div>

      {/* Outcomes */}
      <div className="form-section">
        <h3 className="section-title">Outcomes</h3>
        <textarea
          className="form-textarea"
          placeholder="Key outcomes or agreements..."
          rows={3}
          value={form.outcomes}
          onChange={(e) => handleChange('outcomes', e.target.value)}
        />
      </div>

      {/* Follow-up Actions */}
      <div className="form-section">
        <h3 className="section-title">Follow-up Actions</h3>
        <textarea
          className="form-textarea"
          placeholder="Enter next steps or tasks..."
          rows={3}
          value={form.follow_up_actions}
          onChange={(e) => handleChange('follow_up_actions', e.target.value)}
        />

        <div className="ai-followups">
          <p className="ai-followups-label">AI Suggested Follow-ups:</p>
          <ul className="ai-followups-list">
            {suggestedFollowups.map((f, i) => (
              <li
                key={i}
                className="ai-followup-item"
                onClick={() => {
                  const current = form.follow_up_actions
                  const newVal = current ? `${current}\n• ${f}` : `• ${f}`
                  handleChange('follow_up_actions', newVal)
                }}
              >
                + {f}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Submit */}
      <button type="submit" className="btn-submit" disabled={loading || !form.hcp_name}>
        {loading ? 'Saving...' : 'Save Interaction'}
      </button>
    </form>
  )
}

export default InteractionForm
