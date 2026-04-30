import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api from '../services/api'

export const sendMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, history }, { rejectWithValue }) => {
    try {
      const response = await api.post('/api/chat/history', { message, history })
      return response.data
    } catch (err) {
      return rejectWithValue(err.response?.data || { detail: 'Chat failed' })
    }
  }
)

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [
      {
        role: 'assistant',
        content: 'Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.',
      },
    ],
    loading: false,
    error: null,
  },
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ role: 'user', content: action.payload })
    },
    clearChat(state) {
      state.messages = [
        {
          role: 'assistant',
          content: 'Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.',
        },
      ]
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state) => { state.loading = true; state.error = null })
      .addCase(sendMessage.fulfilled, (state, action) => {
        state.loading = false
        state.messages.push({ role: 'assistant', content: action.payload.response })
      })
      .addCase(sendMessage.rejected, (state, action) => {
        state.loading = false
        state.error = action.payload?.detail || 'Failed to get response'
        state.messages.push({ role: 'assistant', content: 'Sorry, I encountered an error. Please try again.' })
      })
  },
})

export const { addUserMessage, clearChat } = chatSlice.actions
export default chatSlice.reducer
