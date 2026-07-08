import { createAsyncThunk, createSlice, PayloadAction } from '@reduxjs/toolkit';

type InteractionMode = 'form' | 'chat';

type LogItem = {
  id: string;
  title: string;
  description: string;
};

type InteractionState = {
  mode: InteractionMode;
  hcpName: string;
  hcpId: string;
  interactionType: string;
  date: string;
  time: string;
  attendees: string;
  topics: string;
  materials: string;
  samples: string;
  sentiment: 'Positive' | 'Neutral' | 'Negative';
  outcomes: string;
  followUp: string;
  chatInput: string;
  chatResponse: string;
  logs: LogItem[];
  loading: boolean;
};

const initialState: InteractionState = {
  mode: 'form',
  hcpName: 'Dr. Priya Sharma',
  hcpId: '101',
  interactionType: 'Meeting',
  date: new Date().toISOString().slice(0, 10),
  time: '10:30',
  attendees: 'Field rep, clinic manager',
  topics: 'Product efficacy, patient adherence, formulary access',
  materials: 'Brochure, sampling kit',
  samples: '2 starter kits',
  sentiment: 'Positive',
  outcomes: 'HCP requested more safety data and agreed to a follow-up visit.',
  followUp: 'Send recap and schedule next meeting next week.',
  chatInput: 'Log a meeting with Dr. Priya Sharma and mention positive response to efficacy and a follow up next week.',
  chatResponse: '',
  logs: [],
  loading: false,
};

export const sendChatMessage = createAsyncThunk('interaction/sendChatMessage', async (message: string) => {
  const baseUrl = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';
  const response = await fetch(`${baseUrl}/api/agent/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  });
  if (!response.ok) {
    throw new Error('Failed to send chat message');
  }
  return (await response.json()) as { response: string };
});

export const submitFormInteraction = createAsyncThunk('interaction/submitFormInteraction', async (_, thunkApi) => {
  const state = (thunkApi.getState() as { interaction: InteractionState }).interaction;
  const baseUrl = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';
  const response = await fetch(`${baseUrl}/api/tools/log-interaction`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      hcp_id: Number(state.hcpId),
      hcp_name: state.hcpName,
      content: `${state.topics}. ${state.outcomes}. ${state.followUp}`,
      interaction_type: state.interactionType,
      interaction_date: state.date,
      interaction_time: state.time,
      attendees: state.attendees,
      topics_discussed: state.topics,
      materials_shared: state.materials,
      samples_distributed: state.samples,
      hcp_sentiment: state.sentiment,
      outcomes: state.outcomes,
      follow_up_actions: state.followUp,
    }),
  });
  if (!response.ok) {
    throw new Error('Failed to log interaction');
  }
  return (await response.json()) as { interaction_id: number; ai_summary: string };
});

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    setMode(state, action: PayloadAction<InteractionMode>) {
      state.mode = action.payload;
    },
    updateField(state, action: PayloadAction<{ field: keyof InteractionState; value: string }>) {
      const { field, value } = action.payload;
      (state[field] as string) = value;
    },
    addLog(state, action: PayloadAction<LogItem>) {
      state.logs.unshift(action.payload);
    },
    setChatResponse(state, action: PayloadAction<string>) {
      state.chatResponse = action.payload;
    },
  },
  extraReducers(builder) {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.loading = true;
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.chatResponse = action.payload.response;
        state.logs.unshift({
          id: crypto.randomUUID(),
          title: 'AI Chat',
          description: action.payload.response,
        });
      })
      .addCase(sendChatMessage.rejected, (state) => {
        state.loading = false;
        state.chatResponse = 'Unable to reach the backend agent.';
      })
      .addCase(submitFormInteraction.fulfilled, (state, action) => {
        state.loading = false;
        state.logs.unshift({
          id: crypto.randomUUID(),
          title: 'Form Log',
          description: action.payload.ai_summary,
        });
      })
      .addCase(submitFormInteraction.pending, (state) => {
        state.loading = true;
      })
      .addCase(submitFormInteraction.rejected, (state) => {
        state.loading = false;
      });
  },
});

export const { setMode, updateField, addLog, setChatResponse } = interactionSlice.actions;
export default interactionSlice.reducer;
