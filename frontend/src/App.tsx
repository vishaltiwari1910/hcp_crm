import { FormEvent } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import type { AppDispatch, RootState } from './store';
import { sendChatMessage, setMode, submitFormInteraction, updateField } from './store/slices/interactionSlice';

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="stat-card">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function App() {
  const dispatch = useDispatch<AppDispatch>();
  const state = useSelector((root: RootState) => root.interaction);

  const onFormSubmit = async (event: FormEvent) => {
    event.preventDefault();
    await dispatch(submitFormInteraction());
  };

  const onChatSubmit = async (event: FormEvent) => {
    event.preventDefault();
    await dispatch(sendChatMessage(state.chatInput));
  };

  return (
    <div className="page-shell">
      <div className="ambient ambient-left" />
      <div className="ambient ambient-right" />

      <header className="hero">
        <div>
          <p className="eyebrow">AI-First CRM HCP Module</p>
          <h1>Log interactions the way a field rep actually works.</h1>
          <p className="hero-copy">
            A dual-mode screen for structured logging and conversational capture, backed by a LangGraph agent.
          </p>
        </div>
        <div className="hero-badge">
          <span>Groq</span>
          <strong>gemma2-9b-it</strong>
          <small>LangGraph + FastAPI + Redux</small>
        </div>
      </header>

      <section className="stats-row">
        <StatCard label="Mode" value={state.mode === 'form' ? 'Structured Form' : 'Chat Assistant'} />
        <StatCard label="Current HCP" value={state.hcpName} />
        <StatCard label="Sentiment" value={state.sentiment} />
      </section>

      <main className="workspace">
        <section className="panel panel-main">
          <div className="panel-header">
            <div>
              <p className="panel-kicker">Log HCP Interaction</p>
              <h2>Interaction Details</h2>
            </div>
            <div className="mode-switch">
              <button className={state.mode === 'form' ? 'active' : ''} onClick={() => dispatch(setMode('form'))} type="button">
                Form
              </button>
              <button className={state.mode === 'chat' ? 'active' : ''} onClick={() => dispatch(setMode('chat'))} type="button">
                Chat
              </button>
            </div>
          </div>

          {state.mode === 'form' ? (
            <form className="interaction-form" onSubmit={onFormSubmit}>
              <div className="grid two-col">
                <label>
                  HCP Name
                  <input value={state.hcpName} onChange={(e) => dispatch(updateField({ field: 'hcpName', value: e.target.value }))} />
                </label>
                <label>
                  HCP ID
                  <input value={state.hcpId} onChange={(e) => dispatch(updateField({ field: 'hcpId', value: e.target.value }))} />
                </label>
              </div>

              <div className="grid two-col">
                <label>
                  Interaction Type
                  <input value={state.interactionType} onChange={(e) => dispatch(updateField({ field: 'interactionType', value: e.target.value }))} />
                </label>
                <label>
                  Date
                  <input type="date" value={state.date} onChange={(e) => dispatch(updateField({ field: 'date', value: e.target.value }))} />
                </label>
              </div>

              <div className="grid two-col">
                <label>
                  Time
                  <input value={state.time} onChange={(e) => dispatch(updateField({ field: 'time', value: e.target.value }))} />
                </label>
                <label>
                  Sentiment
                  <select value={state.sentiment} onChange={(e) => dispatch(updateField({ field: 'sentiment', value: e.target.value }))}>
                    <option>Positive</option>
                    <option>Neutral</option>
                    <option>Negative</option>
                  </select>
                </label>
              </div>

              <label>
                Attendees
                <textarea value={state.attendees} onChange={(e) => dispatch(updateField({ field: 'attendees', value: e.target.value }))} />
              </label>

              <label>
                Topics Discussed
                <textarea value={state.topics} onChange={(e) => dispatch(updateField({ field: 'topics', value: e.target.value }))} />
              </label>

              <div className="grid two-col">
                <label>
                  Materials Shared
                  <textarea value={state.materials} onChange={(e) => dispatch(updateField({ field: 'materials', value: e.target.value }))} />
                </label>
                <label>
                  Samples Distributed
                  <textarea value={state.samples} onChange={(e) => dispatch(updateField({ field: 'samples', value: e.target.value }))} />
                </label>
              </div>

              <label>
                Outcomes
                <textarea value={state.outcomes} onChange={(e) => dispatch(updateField({ field: 'outcomes', value: e.target.value }))} />
              </label>

              <label>
                Follow-up Actions
                <textarea value={state.followUp} onChange={(e) => dispatch(updateField({ field: 'followUp', value: e.target.value }))} />
              </label>

              <button className="primary-button" type="submit" disabled={state.loading}>
                {state.loading ? 'Saving...' : 'Log Interaction'}
              </button>
            </form>
          ) : (
            <form className="chat-form" onSubmit={onChatSubmit}>
              <label>
                Describe the interaction or ask the agent to log it
                <textarea
                  value={state.chatInput}
                  onChange={(e) => dispatch(updateField({ field: 'chatInput', value: e.target.value }))}
                  placeholder="Example: Log a meeting with Dr. Priya Sharma and mention positive interest in efficacy data."
                />
              </label>
              <button className="primary-button" type="submit" disabled={state.loading}>
                {state.loading ? 'Thinking...' : 'Send to LangGraph Agent'}
              </button>
              <div className="chat-response">
                <p>Assistant response</p>
                <strong>{state.chatResponse || 'Your AI assistant will respond here.'}</strong>
              </div>
            </form>
          )}
        </section>

        <aside className="panel panel-side">
          <div className="panel-header compact">
            <div>
              <p className="panel-kicker">AI Assistant</p>
              <h2>Tool Output</h2>
            </div>
          </div>

          <div className="tool-list">
            <article>
              <h3>Log Interaction</h3>
              <p>Summarizes notes and saves the interaction to the database.</p>
            </article>
            <article>
              <h3>Edit Interaction</h3>
              <p>Updates any logged field without re-entering the whole form.</p>
            </article>
            <article>
              <h3>Search HCP</h3>
              <p>Finds a doctor by name to speed up field rep workflows.</p>
            </article>
            <article>
              <h3>Schedule Follow-up</h3>
              <p>Creates recommended next-step tasks based on priority.</p>
            </article>
            <article>
              <h3>Analyze Sentiment</h3>
              <p>Classifies the conversation tone as positive, neutral, or negative.</p>
            </article>
            <article>
              <h3>Next Actions</h3>
              <p>Suggests the next sales action based on the latest interaction state.</p>
            </article>
          </div>

          <div className="activity-feed">
            <h3>Recent Activity</h3>
            {state.logs.length === 0 ? (
              <p className="empty-state">No logs yet. Submit the form or use the chat assistant.</p>
            ) : (
              state.logs.map((item) => (
                <div className="feed-item" key={item.id}>
                  <strong>{item.title}</strong>
                  <p>{item.description}</p>
                </div>
              ))
            )}
          </div>
        </aside>
      </main>
    </div>
  );
}

export default App;
