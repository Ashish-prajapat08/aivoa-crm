import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import axios from 'axios'

const API = 'http://localhost:8000/api'

export const fetchInteractions = createAsyncThunk('interactions/fetchAll', async () => {
    const res = await axios.get(`${API}/interactions`)
    return res.data
})

export const createInteraction = createAsyncThunk('interactions/create', async (data) => {
    const res = await axios.post(`${API}/interactions`, data)
    return res.data
})

export const updateInteraction = createAsyncThunk('interactions/update', async ({ id, data }) => {
    const res = await axios.put(`${API}/interactions/${id}`, data)
    return res.data
})

export const deleteInteraction = createAsyncThunk('interactions/delete', async (id) => {
    await axios.delete(`${API}/interactions/${id}`)
    return id
})

const interactionSlice = createSlice({
    name: 'interactions',
    initialState: {
        items: [],
        status: 'idle',
        error: null,
    },
    reducers: {},
    extraReducers: (builder) => {
        builder
            .addCase(fetchInteractions.fulfilled, (state, action) => {
                state.items = action.payload
                state.status = 'succeeded'
            })
            .addCase(createInteraction.fulfilled, (state, action) => {
                state.items.push(action.payload)
            })
            .addCase(updateInteraction.fulfilled, (state, action) => {
                const idx = state.items.findIndex((i) => i.id === action.payload.id)
                if (idx !== -1) state.items[idx] = action.payload
            })
            .addCase(deleteInteraction.fulfilled, (state, action) => {
                state.items = state.items.filter((i) => i.id !== action.payload)
            })
    },
})

export default interactionSlice.reducer