export interface PlanResponseEnvelope {
  success: boolean
  message: string
  data: PresentedPlan
  debug?: Record<string, unknown> | null
  warnings: string[]
}

export interface PresentedPlan {
  summary: {
    title: string
    request: string
    selected_skill: string
    destination: string | null
    duration_days: number
    budget: number | null
    budget_currency: string
    knowledge_gap: {
      has_gap: boolean
      reason: string
      missing_dimensions: string[]
      confidence: number
      top_scores: number[]
    }
    knowledge_enrichment: {
      cache_hit: boolean
      used_external_enrichment: boolean
      temporary_documents: number
      long_term_upserts: number
      warnings: string[]
    }
  }
  profile: {
    origin: string | null
    destination: string | null
    departure_date: string | null
    return_date: string | null
    duration_days: number
    budget: number | null
    budget_currency: string
    travel_style: string
    pace: string
    preferences: string[]
    constraints: string[]
    companions: string[]
  }
  knowledge_panel: {
    destination: string | null
    highlights: string[]
    seasonal_tips: string[]
    themed_suggestions: string[]
    rainy_day_options: string[]
    cautions: string[]
    source_breakdown: Record<string, number>
  }
  itinerary_cards: ItineraryCard[]
  budget_cards: {
    headline: {
      total: number
      within_budget: boolean
    }
    breakdown: Array<{ label: string; value: number }>
    optimization_suggestions: string[]
  }
  tool_insights: {
    weather: Array<Record<string, unknown>>
    routes: Array<Record<string, unknown>>
    pois: Array<Record<string, unknown>>
    currency: Record<string, unknown>
    hotel_area: Record<string, unknown>
  }
  reflection_items: {
    approved: boolean
    risks: string[]
    strengths: string[]
    optimization_suggestions: string[]
    revised_items: string[]
  }
  final_notes: string[]
  system_warnings: string[]
  raw_json: Record<string, unknown>
}

export interface ItineraryCard {
  day_label: string
  theme: string
  area: string
  focus: string
  pace: string
  slots: Array<{
    slot: string
    title: string
    location: string
    category: string
    reason: string
    indoor: boolean
    estimated_cost: number
  }>
  notes: string[]
  route_hint: null | {
    from: string
    to: string
    duration_minutes: number
    distance_km: number
    recommended_mode: string
  }
}
