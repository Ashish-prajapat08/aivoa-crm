import React, { useState, useRef, useEffect } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { createInteraction, updateInteraction } from '../store/interactionSlice'
import { sendChatMessage, addUserMessage } from '../store/chatSlice'
import {
    Sparkles, Send, Calendar, Clock, Users,
    Package, FlaskConical, Smile, Meh, Frown, Target, ListChecks
} from 'lucide-react'
import './LogInteractionScreen.css'

const defaultForm = {
    id: null,
    hcp_name: '',
    interaction_type: 'Meeting',
    interaction_date: new Date().toISOString().split('T')[0],
    interaction_time: new Date().toTimeString().slice(0, 5),
    attendees: '',
    topics_discussed: '',
    materials_shared: '',
    samples_distributed: '',
    sentiment: 'Neutral',
    outcomes: '',
    follow_up_actions: '',
}

export default function LogInteractionScreen() {
    const dispatch = useDispatch()
    const chatMessages = useSelector((s) => s.chat.messages)
    const isLoading = useSelector((s) => s.chat.isLoading)

    const [form, setForm] = useState(defaultForm)
    const [chatInput, setChatInput] = useState('')
    const [submitStatus, setSubmitStatus] = useState(null)
    const chatEndRef = useRef(null)

    useEffect(() => {
        chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [chatMessages, isLoading])

    function handleChange(e) {
        const { name, value } = e.target
        setForm((prev) => ({ ...prev, [name]: value }))
    }

    useEffect(() => {
        const lastMsg = chatMessages[chatMessages.length - 1]
        if (lastMsg && lastMsg.role === 'assistant' && lastMsg.interactionData) {
            const data = lastMsg.interactionData
            setForm((prev) => ({
                ...prev,
                id: data.id || prev.id,
                hcp_name: data.hcp_name || prev.hcp_name,
                interaction_type: data.interaction_type || prev.interaction_type,
                interaction_date: data.interaction_date || prev.interaction_date,
                interaction_time: data.interaction_time || prev.interaction_time,
                attendees: data.attendees || prev.attendees,
                topics_discussed: data.topics_discussed || prev.topics_discussed,
                materials_shared: data.materials_shared || prev.materials_shared,
                samples_distributed: data.samples_distributed || prev.samples_distributed,
                sentiment: data.sentiment || prev.sentiment,
                outcomes: data.outcomes || prev.outcomes,
                follow_up_actions: data.follow_up_actions || prev.follow_up_actions,
            }))
        }
    }, [chatMessages])

    async function handleFormSubmit(e) {
        e.preventDefault()
        setSubmitStatus('loading')
        try {
            const payload = {
                hcp_name: form.hcp_name,
                interaction_type: form.interaction_type,
                interaction_date: new Date(form.interaction_date).toISOString(),
                interaction_time: form.interaction_time,
                attendees: form.attendees,
                topics_discussed: form.topics_discussed,
                materials_shared: form.materials_shared ? [{ name: form.materials_shared }] : [],
                samples_distributed: form.samples_distributed ? [{ name: form.samples_distributed }] : [],
                sentiment: form.sentiment,
                outcomes: form.outcomes,
                follow_up_actions: form.follow_up_actions ? [{ action: form.follow_up_actions }] : [],
            }

            if (form.id) {
                // Update existing interaction
                await dispatch(updateInteraction({ id: form.id, data: payload })).unwrap()
            } else {
                // Create new interaction
                await dispatch(createInteraction(payload)).unwrap()
            }

            setSubmitStatus('success')
            // Don't clear form immediately on update, maybe user wants to see it? 
            // Better to show success and maybe clear ID if we want to create new?
            // For now, clear form to reset state.
            setForm(defaultForm)
            setTimeout(() => setSubmitStatus(null), 3000)
        } catch (err) {
            setSubmitStatus('error')
            setTimeout(() => setSubmitStatus(null), 3000)
        }
    }

    async function handleChatSubmit(e) {
        e.preventDefault()
        if (!chatInput.trim() || isLoading) return
        const msg = chatInput
        setChatInput('')
        dispatch(addUserMessage(msg))
        const history = chatMessages.map((m) => ({ role: m.role, content: m.content }))
        dispatch(sendChatMessage({ message: msg, history }))
    }

    return (
        <div className="lis-root">
            <header className="lis-header">
                <h1>Log HCP Interaction</h1>
            </header>

            <div className="lis-body">
                <div className="lis-form-panel">
                    <form onSubmit={handleFormSubmit}>
                        <div className="lis-section-title">Interaction Details</div>

                        <div className="lis-row">
                            <div className="lis-field">
                                <label>HCP Name</label>
                                <input
                                    name="hcp_name"
                                    placeholder="Search or select HCP..."
                                    value={form.hcp_name}
                                    onChange={handleChange}
                                    required
                                />
                            </div>
                            <div className="lis-field">
                                <label>Interaction Type</label>
                                <select name="interaction_type" value={form.interaction_type} onChange={handleChange}>
                                    <option>Meeting</option>
                                    <option>Call</option>
                                    <option>Email</option>
                                    <option>Conference</option>
                                    <option>Virtual</option>
                                </select>
                            </div>
                        </div>

                        <div className="lis-row">
                            <div className="lis-field">
                                <label><Calendar size={14} /> Date</label>
                                <input type="date" name="interaction_date" value={form.interaction_date} onChange={handleChange} required />
                            </div>
                            <div className="lis-field">
                                <label><Clock size={14} /> Time</label>
                                <input type="time" name="interaction_time" value={form.interaction_time} onChange={handleChange} />
                            </div>
                        </div>

                        <div className="lis-field">
                            <label><Users size={14} /> Attendees</label>
                            <input name="attendees" placeholder="Enter names or search..." value={form.attendees} onChange={handleChange} />
                        </div>

                        <div className="lis-field">
                            <label>Topics Discussed</label>
                            <textarea name="topics_discussed" rows={3} placeholder="Enter key discussion points..." value={form.topics_discussed} onChange={handleChange} required />
                        </div>

                        <div className="lis-section-title">Materials Shared / Samples Distributed</div>

                        <div className="lis-field lis-field-inline">
                            <div className="lis-sub-label"><Package size={13} /> Materials Shared</div>
                            <div className="lis-inline-row">
                                <input name="materials_shared" placeholder="No materials added" value={form.materials_shared} onChange={handleChange} />
                            </div>
                        </div>

                        <div className="lis-field lis-field-inline">
                            <div className="lis-sub-label"><FlaskConical size={13} /> Samples Distributed</div>
                            <div className="lis-inline-row">
                                <input name="samples_distributed" placeholder="No samples added" value={form.samples_distributed} onChange={handleChange} />
                            </div>
                        </div>

                        <div className="lis-field">
                            <label>Observed/Inferred HCP Sentiment</label>
                            <div className="lis-sentiment-row">
                                {[
                                    { val: 'Positive', Icon: Smile, cls: 'pos' },
                                    { val: 'Neutral', Icon: Meh, cls: 'neu' },
                                    { val: 'Negative', Icon: Frown, cls: 'neg' },
                                ].map(({ val, Icon, cls }) => (
                                    <label key={val} className={`lis-sentiment-opt ${form.sentiment === val ? 'active-' + cls : ''}`}>
                                        <input
                                            type="radio"
                                            name="sentiment"
                                            value={val}
                                            checked={form.sentiment === val}
                                            onChange={handleChange}
                                        />
                                        <Icon size={16} className={`ico-${cls}`} />
                                        {val}
                                    </label>
                                ))}
                            </div>
                        </div>

                        <div className="lis-field">
                            <label><Target size={14} /> Outcomes</label>
                            <textarea name="outcomes" rows={3} placeholder="Key outcomes or agreements..." value={form.outcomes} onChange={handleChange} />
                        </div>

                        <div className="lis-field">
                            <label><ListChecks size={14} /> Follow-up Actions</label>
                            <textarea name="follow_up_actions" rows={3} placeholder="Enter next steps or tasks..." value={form.follow_up_actions} onChange={handleChange} />
                        </div>

                        <div className="lis-form-footer">
                            {submitStatus === 'success' && <span className="lis-status-ok">✓ Interaction logged!</span>}
                            {submitStatus === 'error' && <span className="lis-status-err">✗ Error logging. Check console.</span>}
                            <button type="button" className="lis-btn-cancel" onClick={() => setForm(defaultForm)}>Cancel</button>
                            <button type="submit" className="lis-btn-submit" disabled={submitStatus === 'loading'}>
                                {submitStatus === 'loading'
                                    ? (form.id ? 'Updating...' : 'Logging...')
                                    : (form.id ? 'Update Interaction' : 'Log Interaction')}
                            </button>
                        </div>
                    </form>
                </div>

                <div className="lis-chat-panel">
                    <div className="lis-chat-header">
                        <Sparkles size={18} />
                        <div>
                            <div className="lis-chat-title">AI Assistant</div>
                            <div className="lis-chat-sub">Log interaction via chat</div>
                        </div>
                    </div>

                    <div className="lis-chat-messages">
                        <div className="lis-msg lis-msg-ai">
                            Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure") or ask for help.
                        </div>

                        {chatMessages.map((msg, i) => (
                            <div key={i} className={`lis-msg ${msg.role === 'user' ? 'lis-msg-user' : 'lis-msg-ai'}`}>
                                {msg.content}
                                {msg.action === 'log_interaction' && (
                                    <div className="lis-logged-badge">✅ Interaction logged to database</div>
                                )}
                            </div>
                        ))}

                        {isLoading && (
                            <div className="lis-msg lis-msg-ai">
                                <span className="lis-dot" /><span className="lis-dot" /><span className="lis-dot" />
                            </div>
                        )}
                        <div ref={chatEndRef} />
                    </div>

                    <form className="lis-chat-input" onSubmit={handleChatSubmit}>
                        <input
                            placeholder="Describe interaction..."
                            value={chatInput}
                            onChange={(e) => setChatInput(e.target.value)}
                            disabled={isLoading}
                        />
                        <button type="submit" disabled={isLoading || !chatInput.trim()}>
                            <Send size={16} /> Log
                        </button>
                    </form>
                </div>
            </div>
        </div>
    )
}