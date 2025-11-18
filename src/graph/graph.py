import asyncio
import os

from dotenv import load_dotenv
from langgraph.graph import END, START, MessagesState, StateGraph

from src.agents.report_generator import report_generator
from src.agents.clarify import clarification_checker, clarifier
from src.agents.planner import planner
from src.agents.supervisor import supervisor, search_worker
from src.states.states import (
    QueryState,
    ReportGenerationState,
    SupervisorState,
)

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

graph = StateGraph(
    MessagesState, input_schema=QueryState, output_schema=ReportGenerationState
)
graph.add_node(clarification_checker)
graph.add_node(clarifier)
graph.add_node(planner)
graph.add_node(supervisor)
graph.add_node(search_worker)
graph.add_node(report_generator)
graph.add_edge(START, "clarification_checker")
graph.add_edge("report_generator", END)
graph = graph.compile()


async def main():
    result = await graph.ainvoke(
        {
            "query": "What are the most expensive car brands? Consider the average price of all cars for that brand. Assume all cars are new, and use MSRP. Only consider cars in the US."
        }
    )
    print("RESULT:", result)
    print("FINAL REPORT:", result["final_report"])


# graph = StateGraph(
#     MessagesState,
#     input_schema=SupervisorState,
#     output_schema=ReportGenerationState,
# )
# graph.add_node(supervisor)
# graph.add_node(search_worker)
# graph.add_node(report_generator)
# graph.add_edge(START, "supervisor")
# graph.add_edge("report_generator", END)
# graph = graph.compile()


# async def main():
#     result = await graph.ainvoke(
#         {
#             "query": "What are the most expensive car brands? Consider the average price of all cars for that brand. Assume all cars are new, and use MSRP. Only consider cars in the US.",
#             "brief": "Plan to determine which car brands are most expensive on average in the US by calculating the average MSRP across all current US-market models and trims for each brand, using MSRP values from official brand sites (and credible references if needed), and ranking brands accordingly.",
#             "steps": [
#                 "Which car brands (marques) have at least one new vehicle for sale in the United States for the latest model year and publish MSRP data for those vehicles?",
#                 "For each identified brand, what are the distinct model names offered new in the US for the latest model year (list each model name once; do not list individual trim names or special editions separately)?",
#                 "For each distinct model name (current model year) listed in the previous step, what is the manufacturer's published base (lowest) MSRP for that model in the United States?",
#                 "Which candidate models are discontinued, not offered for sale in the US for the current model year, or have no published MSRP and therefore must be excluded from calculations?",
#                 "For each brand, using the included models and their base MSRPs, what is the arithmetic mean (simple average) of those base MSRPs?",
#                 "When brands are ranked by the mean MSRP calculated above (descending), which brands occupy the top 10 positions?",
#                 "For each brand in the top-10 ranking, which specific model MSRPs were included, how many models were counted, and what are the source URLs and access dates for each model's MSRP?",
#                 "Are there any ties in mean MSRP values among brands in the ranked list, and if so, which brands are tied and how should tied ranks be presented?",
#                 "Which authoritative public sources (manufacturer MSRP pages, EPA fuel economy MSRP listings, Edmunds, Kelley Blue Book, Cars.com, or other reliable aggregators) will be used to verify and cite each model's base MSRP and the brand/model lists?",
#                 "For transparency, what date should be recorded as the access date for every MSRP and brand-list source to indicate the snapshot used for the analysis?",
#             ],
#             "step_notes": [],
#             "curr_step": 0,
#         }
#     )
#     print(result)


# graph = StateGraph(
#     MessagesState,
#     input_schema=SupervisorState,
#     output_schema=ReportGenerationState,
# )


# graph.add_node(report_generator)
# graph.add_edge(START, "report_generator")
# graph.add_edge("report_generator", END)
# graph = graph.compile()


# async def main():
#     result = await graph.ainvoke(
#         {
#             "brief": "I will identify the most expensive car brands in the U.S. by computing, for each marque sold new in the U.S., the average MSRP across that brand’s models. Assumptions: use the most recent model year’s new-vehicle lineup, use manufacturer MSRP (base model price) for each distinct model (do not average across trims/options), include all marques that sell new cars in the U.S. (including low-volume/exotic brands), and exclude dealer markup, freight, taxes, and used cars. I will source MSRPs from manufacturer sites and authoritative U.S. automotive price lists and report the brands ranked by their average MSRP, noting any brands excluded for lack of U.S. MSRP data.",
#             "steps": [
#                 "What is the most recent model year for new vehicles sold in the United States as listed on U.S. manufacturer websites (i.e., which model year should be used as the reference)?",
#                 "Which automotive marques (brands) offer new light vehicles—passenger cars, SUVs/crossovers, trucks, or vans—for sale in the United States for that model year? Provide a complete list of brands selling new light vehicles in the U.S.",
#                 "For each brand on that list, what are the distinct model names included in that brand’s official U.S. new-vehicle lineup for the selected model year (count each model name once; do not list trims/options separately)?",
#                 "For each distinct model in the U.S. lineup, what is the manufacturer’s MSRP (base model/base-trim price) for the selected model year on the U.S. market?",
#                 "For any model or brand that does not have a publicly listed U.S. MSRP on the manufacturer’s U.S. site, what price information is available from authoritative sources (e.g., press release, MSRP ranges, dealer guidance, or explicit “contact dealer” notes)?",
#                 "Which marques (if any) should be excluded from the analysis because they do not sell new light vehicles in the U.S. or because U.S. MSRP data are not available; state the reason for exclusion for each such marque?",
#                 "For each brand with complete MSRP data, what is the arithmetic mean (average) of the base-model MSRPs across all distinct models in that brand’s U.S. lineup for the selected model year?",
#                 "What is the ranking of brands by their computed average MSRP in descending order (most expensive to least expensive) for the U.S. market based on the calculated averages?",
#                 "What are the exact sources (manufacturer U.S. model/price pages, official price lists, or authoritative automotive pricing databases) used to obtain each model’s MSRP and the brand model lists, cited by brand and model?",
#             ],
#             "curr_step": 9,
#             "step_notes": [
#                 "No exact answer found, but content with best rating is: 1:\nBreakdown of October sales by vehicle type: light trucks were down 2.5% year-on-year to 1,060,967 units, and passenger cars were down 16.8% year-on-year to",
#                 "No exact answer found, but content with best rating is: 4:\nAcura\nAlfa Romeo\nAston Martin\nAudi\nBentley\nBMW\nBuick\nCadillac\nChevrolet\nChrysler\nDodge\nFiat\nFerrari\nFord\nGenesis\nGMC\nHonda\nHyundai\nInfiniti\nIneos\nJaguar\nJeep\nKia\nLamborghini\nLand Rover\nLexus\nLincoln\nLotus\nLucid\nMaserati\nMazda\nMcLaren\nMercedes-Benz\nMini\nMitsubishi\nNissan\nPolestar\nPorsche\nRam\nRivian\nRolls-Royce\nSubaru\nTesla\nToyota\nVolkswagen\nVolvo\nVinFast",
#                 "No exact answer found, but content with best rating is: 1:\n... lineup promises to cater to every kind of driver. Brands like Honda, Toyota, BMW, Mercedes-Benz, and Audi are pushing boundaries with bold",
#                 "No exact answer found, but content with best rating is: 1:\norder dated April 29, 2025, each U.S. vehicle manufacturer may receive a tariff offset equivalent to 3.75 percent of the aggregate MSRP",
#                 "No exact answer found, but content with best rating is: 2:\nPlease contact dealer for latest pricing information.” In my opinion this is not good or bad since every dealer has to play with the same",
#                 "No exact answer found, but content with best rating is: 3:\n- Lancia — Exclude: does not sell new light vehicles in the U.S.; U.S. MSRP data not available.",
#                 "No exact answer found, but content with best rating is: 2:\nSource: Cox Automotive\n\n2025 average MSRP (Q2): $51,125\n\nAverage days' supply (inventory): 82 days\n\nAverage manufacturer incentive: 7%\n\nBrands referenced: Chevrolet, GMC, Buick, Toyota, Ford, Ram, Jeep\n\nExample base-model MSRPs mentioned:\n- Chevrolet Silverado (example shown): ~$50,000\n- Chevrolet Equinox (base): $36,000\n- Chevrolet Trax 1LT (base): $26,000",
#                 "No exact answer found, but content with best rating is: 3:\n1. Ford F-Series: 412,848\n2. Chevrolet Silverado: 284,038\n3. Toyota RAV4: 239,451\n4. Honda CR-V: 212,561\n5. Ram Truck: 174,320\n6. GMC Sierra: 169,182\n7. Chevrolet Equinox: 157,638\n8. Toyota Camry: 155,330\n9. Tesla Model Y: 150,171\n10. Toyota Tacoma: 130,873\n11. Honda Civic: 128,236\n12. Toyota Corolla: 120,052\n13. Chevrolet Trax: 119,593\n14. Hyundai Tucson: 113,310\n15. Nissan Rogue: 109,563\n16. Ford Explorer: 104,929\n17. Tesla Model 3: 101,323\n18. Jeep Grand Cherokee: 99,668\n19. Subaru Forester: 95,972\n20. Subaru Crosstrek: 90,334\n21. Kia Sportage: 87,172\n22. Ford Maverick: 86,056\n23. Jeep Wrangler: 85,613\n24. Nissan Sentra: 85,523\n25. Ford Escape: 82,589",
#                 "No exact answer found, but content with best rating is: 1:\nUS equipment installation rates on cars and light trucks by source, company, brand, and model line for the 2025 mid-model year. Includes air",
#             ],
#         }
#     )
#     print()
#     print("RESULT:", result)
#     print("FINAL REPORT:", result["final_report"])


if __name__ == "__main__":
    asyncio.run(main())
