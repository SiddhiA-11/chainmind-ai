import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export type ThemeMode = 'dark' | 'light'
export type AppPage = 'login' | 'register' | 'upload' | 'pipeline' | 'decision' | 'analytics'

export interface Officer {
  badge_id: string; full_name: string; rank: string; port: string; department: string; country: string
}
export interface UploadedFile {
  id: string; filename: string; size: number; doc_type: string; status: 'ready'; uploadedAt: string
}
export interface ShipmentData {
  origin: string; destination: string; carrier: string; mode: string; priority: string;
}

interface Store {
  theme: ThemeMode; toggleTheme: () => void
  officer: Officer | null; isLoggedIn: boolean
  login: (o: Officer) => void; logout: () => void
  currentPage: AppPage; setPage: (p: AppPage) => void
  caseId: string; setCaseId: (id: string) => void
  selectedScenario: string; setSelectedScenario: (s: string) => void
  goodsCategory: string; setGoodsCategory: (c: string) => void
  officerNotes: string; setOfficerNotes: (n: string) => void
  shipmentData: ShipmentData | null; setShipmentData: (d: ShipmentData) => void
  uploadedFiles: UploadedFile[]
  addFile: (f: UploadedFile) => void
  removeFile: (id: string) => void
  clearFiles: () => void
  pipelineResult: any; setPipelineResult: (r: any) => void
  decision: any; setDecision: (d: any) => void
  caseCounter: number; incrementCase: () => void
}

export const useStore = create<Store>()(
  persist(
    (set, get) => ({
      theme: 'dark',
      toggleTheme: () => {
        const n = get().theme === 'dark' ? 'light' : 'dark'
        set({ theme: n })
        document.documentElement.classList.toggle('dark', n === 'dark')
      },
      officer: null, isLoggedIn: false,
      login: (o) => set({ officer: o, isLoggedIn: true }),
      logout: () => set({ officer: null, isLoggedIn: false, currentPage: 'login', uploadedFiles: [], pipelineResult: null, decision: null }),
      currentPage: 'login', setPage: (p) => set({ currentPage: p }),
      caseId: 'CASE-2025-0848', setCaseId: (id) => set({ caseId: id }),
      selectedScenario: 'forged_footwear', setSelectedScenario: (s) => set({ selectedScenario: s }),
      goodsCategory: 'footwear', setGoodsCategory: (c) => set({ goodsCategory: c }),
      officerNotes: '', setOfficerNotes: (n) => set({ officerNotes: n }),
      shipmentData: null, setShipmentData: (d) => set({ shipmentData: d }),
      uploadedFiles: [],
      addFile: (f) => set((s) => ({ uploadedFiles: [...s.uploadedFiles.filter(x => x.doc_type !== f.doc_type), f] })),
      removeFile: (id) => set((s) => ({ uploadedFiles: s.uploadedFiles.filter(x => x.id !== id) })),
      clearFiles: () => set({ uploadedFiles: [] }),
      pipelineResult: null, setPipelineResult: (r) => set({ pipelineResult: r }),
      decision: null, setDecision: (d) => set({ decision: d }),
      caseCounter: 848,
      incrementCase: () => {
        const n = get().caseCounter + 1
        set({ caseCounter: n, caseId: `CASE-${new Date().getFullYear()}-${String(n).padStart(4, '0')}` })
      },
    }),
    {
      name: 'trademark-shield-v2',
      partialize: (s) => ({ theme: s.theme, officer: s.officer, isLoggedIn: s.isLoggedIn, caseCounter: s.caseCounter, decision: s.decision, selectedScenario: s.selectedScenario, goodsCategory: s.goodsCategory })
    }
  )
)
