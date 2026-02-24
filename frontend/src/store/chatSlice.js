import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import axios from 'axios'

const API = 'http://localhost:8000/api'

export const sendChatMessage = createAsyncThunk('chat/send', async ({ message, history }) => {
    const res = await axios.post(`${API}/chat`, {
        message,
        conversation_history: history,
    })
    return res.data
})

const chatSlice = createSlice({
    name: 'chat',
    initialState: {
        messages: [],
        isLoading: false,
        error: null,
    },
    reducers: {
        addUserMessage: (state, action) => {
            state.messages.push({
                role: 'user',
                content: action.payload,
                timestamp: new Date().toISOString(),
            })
        },
        clearChat: (state) => {
            state.messages = []
        },
    },
    extraReducers: (builder) => {
        builder
            .addCase(sendChatMessage.pending, (state) => {
                state.isLoading = true
                state.error = null
            })
            .addCase(sendChatMessage.fulfilled, (state, action) => {
                state.isLoading = false
                state.messages.push({
                    role: 'assistant',
                    content: action.payload.response,
                    timestamp: new Date().toISOString(),
                    interactionData: action.payload.interaction_data,
                    action: action.payload.action,
                })
            })
            .addCase(sendChatMessage.rejected, (state, action) => {
                state.isLoading = false
                state.error = action.error.message
            })
    },
})

export const { addUserMessage, clearChat } = chatSlice.actions
export default chatSlice.reducer