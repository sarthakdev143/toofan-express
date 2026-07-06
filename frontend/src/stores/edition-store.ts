import { create } from 'zustand';
import { api, type Page, type Story } from '@/lib/api';

interface EditionState {
  selectedEditionId: string | null;
  pages: Page[];
  palette: Story[];
  loading: boolean;
  error: string | null;

  selectEdition: (id: string | null) => void;
  loadPages: (editionId: string) => Promise<void>;
  loadPalette: (filters?: { category?: string; min_score?: number }) => Promise<void>;
  refresh: () => Promise<void>;
}

export const useEditionStore = create<EditionState>((set, get) => ({
  selectedEditionId: null,
  pages: [],
  palette: [],
  loading: false,
  error: null,

  selectEdition: (id) => set({ selectedEditionId: id, pages: [] }),

  loadPages: async (editionId) => {
    set({ loading: true, error: null });
    try {
      const pages = await api.pages.list(editionId);
      set({ pages, loading: false });
    } catch (e) {
      set({ error: e instanceof Error ? e.message : 'Failed to load pages', loading: false });
    }
  },

  loadPalette: async (filters) => {
    set({ loading: true, error: null });
    try {
      const palette = await api.palette.list(filters);
      set({ palette, loading: false });
    } catch (e) {
      set({ error: e instanceof Error ? e.message : 'Failed to load palette', loading: false });
    }
  },

  refresh: async () => {
    const state = get();
    if (state.selectedEditionId) {
      await get().loadPages(state.selectedEditionId);
    }
    await get().loadPalette();
  },
}));
