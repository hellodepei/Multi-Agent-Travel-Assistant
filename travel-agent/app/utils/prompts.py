PROFILING_PROMPT = """
Extract a structured travel profile from the user request.
Focus on destination, dates, duration, budget, preferences, constraints, companions, and travel pace.
"""

DESTINATION_SUMMARY_PROMPT = """
Summarize retrieved destination knowledge into highlights, seasonal advice, themed suggestions, rainy day options, and cautions.
"""

ITINERARY_PLAN_PROMPT = """
Use Plan-and-Solve:
1. Draft overall strategy.
2. Break down by day.
3. Refine morning/afternoon/evening blocks.
Keep the pace aligned with user preferences.
"""

REFLECTION_PROMPT = """
Review the itinerary for overcrowding, location mismatch, budget risk, preference conflict, and missing weather or safety reminders.
"""
