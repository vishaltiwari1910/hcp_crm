import { configureStore } from '@reduxjs/toolkit';
import interactionReducer from './slices/interactionSlice';

export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
