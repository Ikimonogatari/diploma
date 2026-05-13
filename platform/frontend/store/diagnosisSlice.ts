import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import type { PredictResponse } from "@/lib/types";

interface DiagnosisState {
  pendingResult: (PredictResponse & { patientId: string }) | null;
}

const initialState: DiagnosisState = { pendingResult: null };

const diagnosisSlice = createSlice({
  name: "diagnosis",
  initialState,
  reducers: {
    setPendingResult(
      state,
      action: PayloadAction<(PredictResponse & { patientId: string }) | null>
    ) {
      state.pendingResult = action.payload;
    },
  },
});

export const { setPendingResult } = diagnosisSlice.actions;
export default diagnosisSlice.reducer;
