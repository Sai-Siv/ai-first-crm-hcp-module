import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../services/api'

const today = new Date()
const dateStr = today.toISOString().split('T')[0]
const timeStr = today.toTimeString().slice(0, 5)

const initialFormState = {
  hcp_name: '',
  interaction_type: 'Meeting',
  interaction_date: dateStr,
  interaction_time: timeStr,
  attendees: '',
  topics_discussed: '',
  sentiment: 'neutral',
  outcomes: '',
  follow_up_actions: '',
  materials: [],
  samples: [],
}

export const submitInteraction = createAsyncThunk(
  'interaction/submit',
  async (formData, { rejectWithValue }) => {
    try {
      const response = await api.post('/api/interactions', formData)
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || { detail: 'Failed to submit' })
    }
  }
)

export const fetchInteractions = createAsyncThunk(
  'interaction/fetchAll',
  async (_, { rejectWithValue }) => {
    try {
      const response = await api.get('/api/interactions')
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || { detail: 'Failed to fetch' })
    }
  }
)

export const updateInteraction = createAsyncThunk(
  'interaction/update',
  async ({ id, data }, { rejectWithValue }) => {
    try {
      const response = await api.put(`/api/interactions/${id}`, data)
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || { detail: 'Failed to update' })
    }
  }
)

export const fetchHCPs = createAsyncThunk(
  'interaction/fetchHCPs',
  async (search = '', { rejectWithValue }) => {
    try {
      const response = await api.get(`/api/hcps?search=${search}`)
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || { detail: 'Failed to fetch HCPs' })
    }
  }
)

export const fetchProducts = createAsyncThunk(
  'interaction/fetchProducts',
  async (search = '', { rejectWithValue }) => {
    try {
      const response = await api.get(`/api/products?search=${search}`)
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || { detail: 'Failed to fetch products' })
    }
  }
)

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    form: { ...initialFormState },
    interactions: [],
    hcps: [],
    products: [],
    loading: false,
    submitSuccess: false,
    error: null,
    aiSuggestedFollowups: [],
  },
  reducers: {
    updateForm(state, action) {
      const { field, value } = action.payload
      state.form[field] = value
    },
    resetForm(state) {
      state.form = { ...initialFormState }
      state.submitSuccess = false
      state.aiSuggestedFollowups = []
    },
    setAISuggestedFollowups(state, action) {
      state.aiSuggestedFollowups = action.payload
    },
    addMaterial(state, action) {
      state.form.materials.push(action.payload)
    },
    removeMaterial(state, action) {
      state.form.materials.splice(action.payload, 1)
    },
    addSample(state, action) {
      state.form.samples.push(action.payload)
    },
    removeSample(state, action) {
      state.form.samples.splice(action.payload, 1)
    },
    populateFormFromAI(state, action) {
      const data = action.payload
      if (data.hcp_name) state.form.hcp_name = data.hcp_name
      if (data.interaction_type) state.form.interaction_type = data.interaction_type
      if (data.topics_discussed) state.form.topics_discussed = data.topics_discussed
      if (data.sentiment) state.form.sentiment = data.sentiment
      if (data.outcomes) state.form.outcomes = data.outcomes
      if (data.follow_up_actions) state.form.follow_up_actions = data.follow_up_actions
      if (data.attendees) state.form.attendees = data.attendees
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(submitInteraction.pending, (state) => { state.loading = true; state.error = null; })
      .addCase(submitInteraction.fulfilled, (state, action) => {
        state.loading = false
        state.submitSuccess = true
        state.interactions.unshift(action.payload)
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload?.detail || 'Submission failed'
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => { state.interactions = action.payload })
      .addCase(fetchHCPs.fulfilled, (state, action) => { state.hcps = action.payload })
      .addCase(fetchProducts.fulfilled, (state, action) => { state.products = action.payload })
  },
})

export const {
  updateForm, resetForm, setAISuggestedFollowups,
  addMaterial, removeMaterial, addSample, removeSample, populateFormFromAI
} = interactionSlice.actions

export default interactionSlice.reducer
