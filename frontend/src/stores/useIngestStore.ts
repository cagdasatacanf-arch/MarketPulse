import { create } from "zustand";

interface IngestStore {
  /** Goes up after each ingestion. Pages reload their data when it changes. */
  ingestCount: number;
  markIngested: () => void;
}

export const useIngestStore = create<IngestStore>()((set) => ({
  ingestCount: 0,
  markIngested: () => set((state) => ({ ingestCount: state.ingestCount + 1 })),
}));
