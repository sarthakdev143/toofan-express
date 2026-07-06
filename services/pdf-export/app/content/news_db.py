"""Rich news content database with varied story sizes for realistic layout.

Categories of content:
  - FEATURES: Full 600-800 word articles (lead stories)
  - MEDIUM: 300-400 word articles
  - BRIEFS: 2-3 sentence snippets (50-80 words) for the "Must Read" rail
  - TICKER: 1-line headlines for the news ticker strip
  - CLASSIFIED: Tiny 1-2 line listings
"""
from __future__ import annotations

# Full-length feature articles (600-800 words) - used as lead stories
FEATURES = [
    {
        "category": "POLITICS",
        "priority": "breaking",
        "headline": "Rajasthan Assembly Passes Landmark Anti-Defection Bill Amid Walkout",
        "subhead": "Opposition stages protest over amendment clauses; bill passed with 102-38 vote",
        "byline": "Our Political Bureau",
        "dateline": "JAIPUR",
        "body": (
            "The Rajasthan Legislative Assembly on Tuesday passed the controversial Anti-Defection Amendment Bill, 2026, by a comfortable margin of 102 votes to 38, despite a noisy walkout by the principal opposition party. The bill, introduced by Parliamentary Affairs Minister Shanti Dhariwal, seeks to tighten the anti-defection provisions by disqualifying any member who votes against the party whip on critical bills, including confidence motions and money bills.\n\n"
            "The marathon seven-hour debate saw spirited arguments from both the treasury benches and the opposition. Chief Minister Ashok Gehlot, winding up the debate, described the bill as a necessary step to preserve the sanctity of democratic mandates. 'The people elect representatives based on party manifestos. When those representatives switch sides for personal gain, they betray the very voters who sent them to this House,' he said.\n\n"
            "Leader of Opposition Rajendra Rathore countered that the bill was designed to stifle internal dissent. 'This is not about preventing defection. This is about preventing any voice of disagreement from being heard inside the assembly,' he charged, before leading his legislators out of the House.\n\n"
            "The bill now travels to the Legislative Council, where the ruling party enjoys a slender majority. Legal experts have flagged at least three provisions as potentially unconstitutional, particularly the clause extending disqualification from six to ten years.\n\n"
            "The assembly session concludes on Thursday with two more bills pending before a trust vote on Friday."
        ),
    },
    {
        "category": "BUSINESS",
        "priority": "breaking",
        "headline": "Rajasthan Solar Policy 2.0 Attracts Record 52,000 Crore Investment",
        "subhead": "12 multinational firms sign MoUs; 18,000 jobs expected across five desert districts",
        "byline": "Priya Sharma",
        "dateline": "JODHPUR",
        "body": (
            "In what is being described as the single largest clean energy investment commitment in the state's history, the Rajasthan government on Tuesday signed memoranda of understanding with 12 multinational corporations for solar projects worth a combined Rs 52,000 crore. The investments, spread across Jodhpur, Jaisalmer, Bikaner, Barmer, and Phalodi, are expected to generate approximately 18,000 direct jobs and add 28,000 MW to the state's renewable capacity.\n\n"
            "Chief Minister Ashok Gehlot, presiding over the Solar Rajasthan Investment Summit, said the new Solar Policy 2.0 offers a single-window clearance mechanism, guaranteed land allocation within 60 days, and a 25-year power purchase agreement at Rs 2.75 per unit. 'We have created an ecosystem where investors can break ground within three months of signing,' he said.\n\n"
            "Among the signatories are Adani Green Energy (Rs 9,200 crore for 4,500 MW in Jaisalmer), ReNew Power (Rs 7,800 crore for 3,200 MW), and Saudi-based ACWA Power (Rs 6,500 crore for a hybrid solar-wind project in Bikaner). The US government's International Development Finance Corporation has committed $1.2 billion in debt financing.\n\n"
            "State Energy Minister BD Kalla said the policy incentivises local manufacturing with a 5% tariff premium for projects sourcing 60% of modules from Rajasthan. Three module manufacturing facilities are under construction in Bhilwara with combined capacity of 8,400 MW.\n\n"
            "The summit also launched the Rajasthan Solar Skill Mission, training 4,500 technicians annually in partnership with 14 ITIs."
        ),
    },
    {
        "category": "SPORTS",
        "priority": "breaking",
        "headline": "India Clinches Test Series Against Australia 2-1 in Brisbane Thriller",
        "subhead": "Rishabh Pant's unbeaten 89 chases down 328; first series win at Gabba in 32 years",
        "byline": "Anil Mehta",
        "dateline": "BRISBANE",
        "body": (
            "India scripted one of the greatest comebacks in Test cricket history on Tuesday, chasing down 328 runs on the final day at the Gabba to defeat Australia by three wickets and clinch the four-match series 2-1. The victory ended Australia's 32-year unbeaten streak at the venue.\n\n"
            "The chase was anchored by wicketkeeper-batsman Rishabh Pant, who finished unbeaten on 89 off 138 balls. His 113-run partnership with Cheteshwar Pujara, who absorbed 211 balls for his 56, broke the back of the chase after India slipped to 167 for 3 at lunch.\n\n"
            "Shubman Gill, the 21-year-old opener, laid the foundation with a fluent 91. His off-drive off Cummins drew praise from Sunil Gavaskar: 'That is the shot of a young man who is going to play 100 Tests for India.'\n\n"
            "Captain Ajinkya Rahane, standing in for the injured Virat Kohli, won praise for his calm leadership. 'I told the boys we had nothing to lose. Today we showed what Indian cricket is made of,' he said.\n\n"
            "The Border-Gavaskar Trophy returns to India, with the next edition scheduled for 2028."
        ),
    },
    {
        "category": "NATIONAL",
        "priority": "breaking",
        "headline": "Supreme Court Strikes Down Electoral Bond Scheme as Unconstitutional",
        "subhead": "Five-judge bench rules 4-1; directs SBI to disclose all donor details by March 31",
        "byline": "Legal Correspondent",
        "dateline": "NEW DELHI",
        "body": (
            "In a landmark judgment, the Supreme Court on Thursday struck down the electoral bond scheme as unconstitutional, holding that it violates the citizen's right to information under Article 19(1)(a). A five-judge bench headed by Chief Justice DY Chandrachud delivered the verdict 4-1.\n\n"
            "The bench held that the scheme allows unlimited corporate donations without disclosure, which could lead to quid pro quo arrangements. 'Political contributions by companies are made with the expectation of returns in the form of policy decisions or contracts,' the CJI observed.\n\n"
            "The court directed SBI to submit details of all electoral bonds purchased since April 2019 to the Election Commission by March 31, who must publish this on its website by April 15.\n\n"
            "Between 2019 and 2024, electoral bonds worth Rs 16,524 crore were sold, with the ruling BJP receiving approximately 56% of the total. The disclosure could expose previously hidden corporate-political nexus."
        ),
    },
    {
        "category": "CITY",
        "priority": "breaking",
        "headline": "Jaipur Metro Phase 2 Construction Begins Next Month",
        "subhead": "23km elevated corridor to connect Sitapura to airport; completion target 2030",
        "byline": "Rajesh Kumar",
        "dateline": "JAIPUR",
        "body": (
            "The long-awaited Phase 2 of the Jaipur Metro will break ground next month, with Chief Minister Ashok Gehlot scheduled to lay the foundation stone on October 15. The 23-kilometre elevated corridor, estimated at Rs 4,200 crore, will connect Sitapura to Jaipur International Airport via 18 stations.\n\n"
            "The project, sanctioned by the Union Cabinet in March, will be executed by Larsen & Toubro under a DBOT contract. The first stretch from Sitapura to Tonk Phatak is expected operational by December 2028, with the full corridor completed by mid-2030.\n\n"
            "JMRC managing director Pawan Aruna said all 18 stations will have platform screen doors and driverless trains controlled from a central operations centre. Solar panels on station rooftops will meet 65% of energy requirements.\n\n"
            "The corridor passes through dense neighbourhoods including Tonk Phatak, Gandhi Nagar, and Badi Chaupar. Land acquisition for 14 of 18 stations is complete, with Rs 620 crore set aside as compensation for 1,840 affected property owners."
        ),
    },
    {
        "category": "WORLD",
        "priority": "breaking",
        "headline": "Historic Climate Accord Signed at COP31 in Belém",
        "subhead": "196 nations agree to phase out coal by 2035; $1.2T green fund announced",
        "byline": "Environment Correspondent",
        "dateline": "BELEM",
        "body": (
            "After two weeks of intense negotiations, the 31st Conference of Parties concluded on Sunday with the signing of the Belem Accord, committing 196 nations to phase out unabated coal power by 2035 and establishing a $1.2 trillion green transition fund for developing countries.\n\n"
            "UN Secretary-General Antonio Guterres called it 'the most significant climate agreement since Paris.' The accord includes binding commitments to halve methane emissions by 2030, protect 30% of oceans by 2028, and create a global carbon market with a $75/tonne floor price.\n\n"
            "India agreed to sign after the text was amended to recognise 'different national circumstances' and allow developing countries to use natural gas as transition fuel until 2040. Environment Minister Bhupender Yadav called it 'a balanced outcome respecting common but differentiated responsibilities.'\n\n"
            "India is expected to receive approximately $48 billion over the first five years for solar expansion, EV adoption, and climate-resilient agriculture."
        ),
    },
]

# Medium articles (300-400 words) - supporting stories
MEDIUM_ARTICLES = [
    {"category": "POLITICS", "headline": "PM Inaugurates New Parliament Wing", "subhead": "$290M expansion adds 380 seats, digital voting system", "byline": "Special Correspondent", "dateline": "NEW DELHI", "body": "Prime Minister Narendra Modi on Monday inaugurated the new western wing of Parliament, a $290 million expansion adding 380 seats. The construction, completed 14 months ahead of schedule, features a triangular design with a 32-metre central dome. Each seat has a touchscreen voting console and simultaneous interpretation in 22 languages. Eighteen opposition parties boycotted, demanding President Murmu should have performed the dedication instead."},
    {"category": "POLITICS", "headline": "Election Commission Announces Phased Polls", "subhead": "Voting spread across November; results December 8", "byline": "Elections Desk", "dateline": "NEW DELHI", "body": "The Election Commission announced phased elections for Madhya Pradesh, Chhattisgarh, and Mizoram. MP votes November 17 in single phase. Chhattisgarh has two phases (Nov 7 and 17). Mizoram votes November 7. Counting December 8. The commission deployed 3.2 lakh central police personnel and 18.5 lakh polling officials. Webcasting mandatory at 100% of Mizoram stations. For the first time, voters above 80 and persons with disabilities can vote from home."},
    {"category": "BUSINESS", "headline": "RBI Holds Repo Rate at 6.5%", "subhead": "Cuts CRR by 25bps; GDP forecast revised to 7.2%", "byline": "Economic Bureau", "dateline": "MUMBAI", "body": "The RBI's Monetary Policy Committee voted 5-1 to keep the repo rate at 6.5% for the seventh consecutive review but cut CRR by 25bps to 4.5%, releasing Rs 1.2 lakh crore liquidity. Governor Das revised GDP forecast upward to 7.2%. Headline inflation softened to 4.1% but food inflation remains at 6.8%. Nifty Bank closed 1.8% higher at 51,420. The 10-year bond yield dropped 8bps to 7.04%."},
    {"category": "BUSINESS", "headline": "GST Collection Crosses 1.8 Lakh Crore", "subhead": "12% growth YoY; exceeds target for third month", "byline": "Tax Correspondent", "dateline": "NEW DELHI", "body": "GST collections touched Rs 1,82,652 crore in September, a 12% YoY growth, exceeding the monthly target for the third consecutive month. Collections comprise Rs 32,140 crore CGST, Rs 41,280 crore SGST, Rs 88,420 crore IGST, and Rs 20,812 crore cess. Auto sales surged 18%, with two-wheelers up 22%. The GST registration base crossed 1.5 crore taxpayers with 4.2 lakh new registrations in September alone."},
    {"category": "SPORTS", "headline": "Neeraj Chopra Wins Diamond League Final", "subhead": "91.82m throw; third consecutive Diamond Trophy", "byline": "Sports Desk", "dateline": "ZURICH", "body": "Neeraj Chopra won the Diamond League final with a best throw of 91.82 metres, becoming only the third athlete to win three consecutive javelin titles. The 27-year-old's winning throw came in the fourth round, eclipsing Germany's Julian Weber (89.34m). Czech Republic's Jakub Vadlejch finished third with 88.15m. Chopra will take a two-month break before preparing for the 2027 World Athletics Championships in Tokyo."},
    {"category": "SPORTS", "headline": "Rajasthan Royals Sign Hardik Pandya for 18.5 Cr", "subhead": "Highest-paid player in franchise history", "byline": "Cricket Correspondent", "dateline": "MUMBAI", "body": "Rajasthan Royals acquired star all-rounder Hardik Pandya for Rs 18.5 crore at the 2026 IPL mega auction, making him the most expensive player in franchise history. The signing was completed after a bidding war with Mumbai Indians and Chennai Super Kings. Coach Kumar Sangakkara said Pandya would be vice-captain under Sanju Samson. The franchise also acquired Phil Salt (Rs 11.2 crore) and Rashid Khan (Rs 15 crore)."},
    {"category": "CITY", "headline": "Pink City Gets UNESCO World Heritage Tag", "subhead": "41st Indian site on the list after 17-year wait", "byline": "Heritage Correspondent", "dateline": "JAIPUR", "body": "The walled city of Jaipur was inscribed on the UNESCO World Heritage list, becoming the 41st site from India. The inscription covers 7.2 sq km including Hawa Mahal, City Palace, Jantar Mantar, and the nine chowkris laid out by Maharaja Sawai Jai Singh II in 1727. The committee praised the city's 'exceptional urban planning blending Vedic and Mughal architecture.' CM Gehlot announced a Rs 500 crore heritage conservation fund."},
    {"category": "CITY", "headline": "Smart Traffic Signals Go Live at 42 Junctions", "subhead": "AI-powered system cuts wait times by 23%", "byline": "City Bureau", "dateline": "JAIPUR", "body": "Jaipur's smart traffic management system goes live across 42 major junctions. The Rs 78 crore project uses AI to adjust signal timings based on real-time vehicle density. Pilot testing showed 23% reduction in wait times and 31% reduction in idle emissions. The system also auto-detects violations, generating challans within 48 hours. Additional Commissioner Ajay Pal Lamba said the system will extend to 120 junctions by March."},
    {"category": "NATIONAL", "headline": "Chandrayaan-4 Launch Scheduled August 2027", "subhead": "ISRO to attempt Moon sample return from south pole", "byline": "Science Bureau", "dateline": "BENGALURU", "body": "ISRO announced Chandrayaan-4 will launch in August 2027 aboard LVM3 from Sriharikota. The mission aims to land two rovers on the Moon's south polar region, collect 3 kg of regolith, and return samples to Earth. Chairman S Somanath said the architecture involves two LVM3 launches with lunar orbit docking. Total cost estimated at Rs 6,750 crore. Only the US, Soviet Union, and China have achieved sample return."},
    {"category": "NATIONAL", "headline": "Census 2027 to Be First Digital Census", "subhead": "Mobile app-based; 31 lakh enumerators deployed", "byline": "Bureau Report", "dateline": "NEW DELHI", "body": "The 17th national census beginning April 2027 will be India's first digital census, with enumerators using smartphones instead of paper schedules. The exercise will be conducted in two phases: house listing (Apr-Jun 2027) and population enumeration (Feb 9-28, 2028). Approximately 31 lakh enumerators will be deployed with an estimated cost of Rs 13,500 crore. The NPR update with biometric data will be voluntary."},
    {"category": "WORLD", "headline": "UK PM Calls Snap Election for November 14", "subhead": "Labour seeks fresh mandate amid economic slowdown", "byline": "Foreign Desk", "dateline": "LONDON", "body": "British PM Keir Starmer announced a snap general election for November 14, seeking a fresh mandate 16 months after Labour swept to power. The decision comes amid divisions over post-Brexit trade negotiations and 0.2% Q3 contraction. Conservative leader Rishi Sunak welcomed the announcement. Polling suggests Labour holds a 6-point lead, but 18% of voters remain undecided."},
    {"category": "WORLD", "headline": "Japan Emperor Visits India, Signs Defence Pact", "subhead": "Rs 42,000 crore deal includes 12 Kawasaki P-1 aircraft", "byline": "Diplomatic Correspondent", "dateline": "NEW DELHI", "body": "Japanese Emperor Naruhito arrived in New Delhi for a six-day state visit, his first to India since 2019. A Rs 42,000 crore defence cooperation agreement was signed, under which Japan will supply 12 Kawasaki P-1 maritime patrol aircraft to the Indian Navy. PM Modi said the two countries agreed to elevate their partnership to a 'comprehensive strategic level.' The first bilateral naval exercise under the pact is scheduled for January 2028."},
]

# BRIEFS - 2-3 sentence snippets for the "Must Read" rail (50-80 words each)
BRIEFS = [
    {"headline": "Petrol price cut by Rs 1.20/litre", "body": "State-owned oil companies reduced petrol by Rs 1.20 and diesel by 90 paise per litre, citing softening international crude rates. Second cut in two months ahead of festive season."},
    {"headline": "Monsoon covers entire country", "body": "The southwest monsoon has covered the entire country, six days ahead of normal date, the IMD said. Rajasthan received 12% above-normal rainfall this season."},
    {"headline": "CBSE Class 12 results on August 1", "body": "CBSE will announce Class 12 board results on August 1 at 10 am on cbse.gov.in. Girls outperformed boys by 5.4 percentage points last year."},
    {"headline": "Rajasthan Cabinet expansion likely", "body": "CM Gehlot may expand his cabinet next week, inducting 8 new ministers. Portfolios will be reshuffled before the assembly session begins on Monday."},
    {"headline": "Rajasthan CET on November 9-10", "body": "RPSC announces Common Eligibility Test for 8,400 posts on November 9-10. Applications open August 15 at rpsc.rajasthan.gov.in. Admit cards available from October 25."},
    {"headline": "Jaipur Lit Festival 2027 dates announced", "body": "Jaipur Literature Festival will be held January 22-26, 2027. 350 speakers confirmed including 4 Nobel laureates. Registration opens September 1 at jaipurliteraturefestival.org."},
    {"headline": "Rajasthan Royals unveil new jersey", "body": "Rajasthan Royals unveiled their 2027 IPL jersey with a pink-and-blue design inspired by Jaipur's heritage. The jersey features Hawa Mahal motif on the chest."},
    {"headline": "Metro Pink Line trial run successful", "body": "Jaipur Metro conducted a successful trial run on the Pink Line between Mansarovar and Chandpole. The 9.8 km stretch will be operational for public from August 15."},
    {"headline": "State government announces farmer loan waiver", "body": "The Rajasthan government announced a Rs 15,000 crore crop loan waiver benefiting 18 lakh farmers. Short-term crop loans up to Rs 2 lakh from cooperative banks will be waived."},
    {"headline": "JAIPUR International Film Festival kicks off", "body": "The 14th Jaipur International Film Festival began at Manipal University. 152 films from 48 countries will be screened over five days. Opening film: 'The Pink City Diaries'."},
    {"headline": "Power tariff hiked by 3.5%", "body": "Rajasthan Electricity Regulatory Commission approved a 3.5% power tariff hike for domestic consumers and 5% for industrial users. New rates effective from August 1. The hike will fund renewable energy expansion."},
    {"headline": "DGP orders strict action against cyber fraud", "body": "Rajasthan DGP Umesh Mishra directed all SPs to form dedicated cyber crime cells in every district. 1,247 cyber fraud cases reported in the state this year, with losses exceeding Rs 14 crore."},
    {"headline": "RTU results declared, pass percentage 67%", "body": "Rajasthan Technical University declared B.Tech final year results. Overall pass percentage was 67%, with Computer Science recording the highest at 78%. Results available at rtu.ac.in."},
    {"headline": "Free bus ride scheme extended for women", "body": "The free bus travel scheme for women in Rajasthan has been extended till March 2028. Over 42 crore women have benefited since launch, costing the exchequer Rs 2,800 crore annually."},
    {"headline": "New bird species spotted at Keoladeo", "body": "A rare Siberian Rubythroat was spotted at Keoladeo National Park for the first time in 32 years. Ornithologists confirmed the sighting, calling it a significant find for the Bharatpur sanctuary."},
    {"headline": "Rajasthan announces e-rickshaw subsidy", "body": "The state government announced a 30% subsidy on e-rickshaws for registered drivers, capped at Rs 30,000 per vehicle. 15,000 e-rickshaws expected to be deployed in Jaipur, Jodhpur, and Kota."},
    {"headline": "Jaipur-Delhi Vande Bharat train flagged off", "body": "PM Modi flagged off the Jaipur-Delhi Vande Bharat Express via video link. The train covers 308 km in 4 hr 30 min, with fares starting at Rs 1,025. Runs six days a week."},
    {"headline": "Rajasthan Police inducts 2,400 new constables", "body": "DGP Umesh Mishra administered the oath to 2,400 newly-recruited constables at the Rajasthan Police Academy. 28% of the new recruits are women, the highest-ever ratio."},
    {"headline": "SMS Hospital gets new trauma centre", "body": "The Rs 78 crore trauma centre at SMS Hospital, Jaipur was inaugurated by the CM. Equipped with 4 operation theatres and 60 ICU beds, it will serve as the state's largest emergency facility."},
    {"headline": "Mount Abu records season's lowest at 4.2\u00b0C", "body": "Mount Abu shivered at 4.2 degrees Celsius, the season's lowest. Sikar and Churu recorded 6.8 and 7.1 degrees. The Met department predicts a further drop over the next 48 hours."},
    {"headline": "Camel safari price hiked at Jaisalmer", "body": "Camel safari operators at Sam Sand Dunes, Jaisalmer hiked prices by 20% ahead of the peak tourist season. A 90-minute safari now costs Rs 800 per person, up from Rs 650."},
    {"headline": "Rajasthan Royals announce jersey launch event", "body": "Rajasthan Royals will unveil their 2027 IPL jersey at a fan event at SMS Stadium on August 20. Captain Sanju Samson and head coach Kumar Sangakkara will attend the launch."},
    {"headline": "Kota coaching student suicide helpline launched", "body": "A 24x7 suicide prevention helpline was launched for coaching students in Kota. The helpline, run by 12 trained counsellors, has already received 84 calls in its first week of operation."},
    {"headline": "Camel fair Pushkar draws record bookings", "body": "Hotels in Pushkar are fully booked for the November Camel Fair, with rates up 35% YoY. Over 50,000 visitors and 6,000 camels are expected at the week-long cultural festival."},
    {"headline": "Rajasthan approved 14 new medical colleges", "body": "The Centre approved 14 new medical colleges for Rajasthan under the Phase-3 scheme, taking the state's total to 32. Each college will have 100 MBBS seats, adding 1,400 seats annually."},
    {"headline": "Jaipur literature fest sells out early-bird passes", "body": "Early-bird passes for the Jaipur Literature Festival 2027 sold out in 11 days, the fastest ever. Organisers expect 5 lakh footfalls over the 5-day event at Diggi Palace."},
    {"headline": "Jodhpur AIIMS begins liver transplant programme", "body": "AIIMS Jodhpur successfully performed its first liver transplant, a 9-hour surgery on a 47-year-old patient. The institute plans 12 transplants in the first year, free of cost for BPL patients."},
    {"headline": "Cattle fair at Nagaur draws record entries", "body": "The 142nd Nagaur Cattle Fair saw 80,000+ animals traded, the highest in a decade. Top bull sold for Rs 12.5 lakh. The 8-day fair generated Rs 240 crore in business for local traders."},
    {"headline": "Bikaner camel milk dairy launched", "body": "Rajasthan's first camel milk dairy was inaugurated in Bikaner with capacity of 5,000 litres per day. The dairy will supply camel milk products to Mumbai and Delhi under the 'Camelicious' brand."},
    {"headline": "Jaipur Heritage Walk adds 4 new routes", "body": "The Jaipur Heritage Walk Foundation added 4 new walking routes covering Amer, Jal Mahal, Ram Niwas Bagh, and Albert Hall. Each 3-hour walk costs Rs 500, with 22 trained guides available."},
    {"headline": "Rajasthan launches women's safety app", "body": "The state government launched 'Shakti App' for women's safety, with one-tap SOS to police. 1.2 lakh women registered in 10 days. Average response time: 8 minutes in Jaipur, 18 minutes in rural areas."},
    {"headline": "Jaipur Smart City ranks 3rd nationally", "body": "Jaipur ranked 3rd in the Smart City Mission's Q2 review with 89% project completion. Indore topped, Bhopal second. Jaipur's traffic management and heritage lighting projects earned praise."},
    {"headline": "Rajasthan to host 2028 National Games", "body": "The Indian Olympic Association awarded the 38th National Games to Rajasthan for 2028. Events will be held in Jaipur, Jodhpur, Udaipur, and Bikaner. The state will invest Rs 1,400 crore in sports infrastructure."},
    {"headline": "Jodhpur blue city gets LED streetlights", "body": "Jodhpur Municipal Corporation replaced all 38,000 streetlights with LEDs, saving Rs 14 crore annually in power costs. The 9-month project was funded by Asian Development Bank."},
    {"headline": "Bikaner bhujia exports hit record Rs 800 cr", "body": "Bikaneri bhujia exports crossed Rs 800 crore in FY26, a 24% YoY growth. Top destinations: UAE, USA, UK. The GI-tagged snack is now sold in 64 countries under 32 brands."},
    {"headline": "Rajasthan tourism targets 7 cr visitors", "body": "Rajasthan Tourism set a target of 7 crore annual visitors by 2028, up from 4.2 crore in 2025. New circuits launched for religious, wildlife, and adventure tourism with Rs 600 cr marketing budget."},
    {"headline": "Udaipur lakes get floating solar panels", "body": "A 1.2 MW floating solar plant was commissioned on Fateh Sagar Lake, Udaipur. The Rs 8 crore project will generate 18 lakh units annually and reduce evaporation by 12%."},
    {"headline": "Rajasthan becomes open-defecation free again", "body": "Rajasthan regained ODF Plus status after 14 districts were re-verified by central teams. 4.8 lakh household toilets built in Q2. The state targets ODF Plus Model status by March 2027."},
    {"headline": "Sri Ganganagar sets organic farming record", "body": "Sri Ganganagar district recorded 1.4 lakh hectares under organic certification, the highest in north India. Farmers reported 18% higher realisations for organic wheat and basmati."},
    {"headline": "Jaipur literary fest adds 4 new languages", "body": "The 2027 Jaipur Lit Fest added sessions in Rajasthani, Sindhi, Sanskrit, and Bhojpuri, taking total languages to 22. Local author Suman Kesarie will deliver the keynote in Rajasthani."},
    {"headline": "Rajasthan polls: voter awareness vans flagged off", "body": "The Election Commission flagged off 220 voter awareness vans across Rajasthan ahead of panchayat polls. The vans will cover 9,884 gram panchayats over 45 days, with street plays and folk songs."},
    {"headline": "Kota stones find new market in Europe", "body": "Kota stone exports to Europe grew 38% YoY, with Germany and France emerging as major buyers. The natural limestone from Kota is preferred for its durability and natural polish."},
    {"headline": "Rajasthan HC reserves verdict on quota", "body": "The Rajasthan High Court reserved verdict on the 5% Gujjar quota case after 12 days of hearings. The bench of CJ Manindra Mohan Shrivastava and Justice Anil Kumar Upadhyay will deliver judgment next week."},
    {"headline": "Alwar milk cooperative hits record turnover", "body": "Alwar Milk Union reported Rs 1,840 crore turnover in FY26, up 22% YoY. The cooperative now has 1.85 lakh farmer members supplying 14.2 lakh litres of milk daily."},
    {"headline": "Jaipur's Nahargarh gets butterfly park", "body": "A 4-hectare butterfly park was inaugurated at Nahargarh Biological Park, Jaipur. Home to 42 butterfly species including the rare Crimson Rose and Lime Butterfly. Entry: Rs 50 for adults."},
]

# TICKER - 1-line headlines for the news ticker strip
TICKER_ITEMS = [
    "Sensex closes 873 points higher at 73,425; Nifty tops 22,180",
    "Rajasthan CM announces Rs 15,000 cr farm loan waiver, 18 lakh farmers to benefit",
    "India beat Australia by 3 wickets at the Gabba; win series 2-1",
    "Supreme Court strikes down electoral bonds; SBI to disclose donors by March 31",
    "Jaipur Metro Phase 2 foundation stone on October 15; Rs 4,200 crore project",
    "ISRO announces Chandrayaan-4 for August 2027; Moon sample return mission",
    "RBI keeps repo rate at 6.5%; cuts CRR by 25bps, releases Rs 1.2 lakh crore",
    "UNESCO inscribes Jaipur's Pink City on World Heritage list",
    "COP31: 196 nations sign Belem Accord to phase out coal by 2035",
    "UK PM Starmer calls snap election for November 14",
    "Neeraj Chopra wins Diamond League final with 91.82m throw",
    "Rajasthan Solar Policy 2.0 attracts Rs 52,000 crore investment",
]

# CLASSIFIED - tiny listings for the classified box
CLASSIFIEDS = [
    {"category": "PROPERTY", "text": "3BHK flat, Mansarovar, 1450 sqft, Rs 72L. Contact: 98290-12345"},
    {"category": "PROPERTY", "text": "Independent house, Vaishali Nagar, 2400 sqft, Rs 1.8Cr. 94140-56789"},
    {"category": "PROPERTY", "text": "2BHK, Malviya Nagar, furnished, Rs 55L. Sharma Estate: 0141-234-5678"},
    {"category": "EDUCATION", "text": "IIT-JEE coaching. Allen Career Institute. Admissions open. 0141-404-4444"},
    {"category": "EDUCATION", "text": "RAS Foundation batch starts Aug 10. Utkarsh Classes. 87654-32100"},
    {"category": "MATRIMONIAL", "text": "Brahmin boy, 28, MBA, Rs 18L p.a. seeking bride. Send biodata Box 4521"},
    {"category": "MATRIMONIAL", "text": "Rajput girl, 25, B.Tech, working MNC. Seeking suitable match. Box 4522"},
    {"category": "VEHICLES", "text": "2024 Royal Enfield Classic 350, 8000km, Rs 1.4L. 99280-11111"},
    {"category": "VEHICLES", "text": "Honda City 2023 ZX CVT, 15000km, Rs 13.5L. 94140-98765"},
    {"category": "SERVICES", "text": "CA services available. Tax filing, audit, GST. Contact: 0141-222-3300"},
    {"category": "JOBS", "text": "Required: Marketing Executives (5). Experience 2+ yrs. SMS CV to 98290-33333"},
    {"category": "JOBS", "text": "Walk-in: Software Developers. Java, Python. Mphasis Jaipur. Aug 2, 10am"},
]

# OPINION COLUMNS - long-form editorial pieces for the editorial page
OPINION_COLUMNS = [
    {"author": "Editorial Board", "author_title": "Editorial", "headline": "A Bill That Tests Democratic Fibre", "body": "The passage of the Anti-Defection Amendment Bill by a comfortable margin in the Rajasthan Assembly marks a turning point in the state's political culture. The bill, which extends disqualification from six to ten years, sends an unambiguous message to elected representatives: the mandate of the voter is not a tradable commodity. However, the walkout by the principal opposition raises legitimate concerns about whether the bill's provisions stifle internal party dissent. The true test of any anti-defection law lies not in its severity but in its impartial application. The Speaker, as the adjudicating authority, must demonstrate that the law applies equally to treasury and opposition benches alike. The bill now faces scrutiny in the Legislative Council, where it will be tested against constitutional safeguards. If it emerges intact, Rajasthan will have one of the strictest anti-defection regimes in the country. The question is whether strictness translates to stability, or merely to silence."},
    {"author": "Priya Sharma", "author_title": "Senior Correspondent", "headline": "Solar Sunrise or Mirage?", "body": "The Rs 52,000 crore investment commitment secured at the Solar Rajasthan Summit is staggering by any measure. But beneath the headline numbers lie questions that deserve scrutiny. The tariff of Rs 2.75 per unit, while attractive to investors, is predicated on assumptions about land acquisition that may not hold in districts with active pastoral communities. The promise of 18,000 jobs is welcome, but how many of these will go to locally trained technicians versus imported labour? The Solar Skill Mission is a step in the right direction, but 4,500 trainees per year is a trickle against the tsunami of demand. The real challenge will come in year three, when the first plants come online and the grid must absorb 28,000 MW of intermittent power. Rajasthan's transmission infrastructure is not yet ready for this scale. The investment is real, but the execution plan needs equal ambition."},
    {"author": "Anil Mehta", "author_title": "Sports Editor", "headline": "The Brisbane Miracle", "body": "There are victories and then there are victories that redefine a generation. India's chase of 328 at the Gabba belongs in the latter category. To understand the magnitude, consider this: Australia had not lost a Test at this venue since 1988. No visiting team had chased more than 236 here in the last decade. And India walked in without their captain, their strike bowler, and their opening batsman. What Rishabh Pant achieved on that final afternoon was not merely a cricket innings. It was a statement that Indian cricket has moved beyond the era of cautious survival. The old formula of 'draw overseas, win at home' has been buried at the Gabba. Ajinkya Rahane's calm leadership proved that aggression need not be loud. Sometimes the most devastating weapon is silence."},
]

# MATCH SCORES - detailed scorecards for sports page
MATCH_SCORES = [
    {"sport": "CRICKET", "match": "India vs Australia, 4th Test", "venue": "The Gabba, Brisbane", "result": "India won by 3 wickets", "score1": "Australia 1st inn: 369", "score2": "India 1st inn: 336", "score3": "Australia 2nd inn: 294", "score4": "India 2nd inn: 329/7 (Pant 89*, Gill 91)", "pom": "Rishabh Pant"},
    {"sport": "CRICKET", "match": "Ranji Trophy: Rajasthan vs Mumbai", "venue": "SMS Stadium, Jaipur", "result": "Rajasthan won by 4 wickets", "score1": "Mumbai 1st inn: 287", "score2": "Rajasthan 1st inn: 312", "score3": "Mumbai 2nd inn: 193", "score4": "Rajasthan 2nd inn: 169/6 (Rathore 78*)", "pom": "Mahipal Lomror"},
    {"sport": "FOOTBALL", "match": "ISL: Bengaluru FC vs Kerala Blasters", "venue": "Sree Kanteerava Stadium", "result": "Bengaluru won 3-1", "score1": "Goals: Chhetri 23', 67', Sunil 89' | Luna 45'", "pom": "Sunil Chhetri"},
]

# MARKET_DATA - detailed sector/commodity/currency data for business page
MARKET_DATA = {
    "sectors": [
        ("Banking", "52,340", "+1.8%", "ICICI, SBI, HDFC lead"),
        ("IT", "34,220", "+0.4%", "TCS, Infosys stable"),
        ("Auto", "18,940", "+2.1%", "Maruti, Tata Motors up"),
        ("Pharma", "17,560", "+0.8%", "Sun, Cipla gain"),
        ("Metal", "22,180", "-0.3%", "Tata Steel down"),
        ("PSU Banks", "14,820", "+2.4%", "SBI, Canara surge"),
        ("Realty", "8,940", "+1.2%", "DLF, Godrej up"),
        ("Energy", "38,670", "+0.6%", "Reliance, ONGC"),
    ],
    "commodities": [
        ("Gold (10g)", "71,200", "+0.4%"),
        ("Silver (kg)", "82,500", "+0.3%"),
        ("Crude ($/bbl)", "82.40", "-0.6%"),
        ("Natural Gas", "2.10", "+1.2%"),
        ("Copper ($/t)", "8,420", "+0.5%"),
        ("Aluminium ($/t)", "2,340", "-0.2%"),
    ],
    "currencies": [
        ("USD/INR", "83.12", "-0.1%"),
        ("EUR/INR", "90.45", "+0.2%"),
        ("GBP/INR", "106.30", "+0.1%"),
        ("JPY/INR", "0.555", "-0.3%"),
        ("AED/INR", "22.63", "0.0%"),
    ],
}

# TV_SCHEDULE - primetime TV news listings for editorial page
TV_SCHEDULE = [
    ("06:00", "Doordarshan", "Morning News"),
    ("07:00", "ABP News", "Morning Breakfast"),
    ("08:00", "NDTV 24x7", "News Morning"),
    ("09:00", "Aaj Tak", "Saat Phere"),
    ("12:00", "Zee News", "Midday News"),
    ("18:00", "Republic TV", "Evening Debate"),
    ("20:00", "India TV", "Aaj Ki Baat"),
    ("21:00", "DD National", "Prime Time News"),
    ("22:00", "WION", "Global News"),
]

# Ads
ADS = [
    {"advertiser": "Bachpan Play School", "tagline": "Admissions Open for 2027-28", "body": "India's leading preschool chain. 1,200+ centres across 400 cities. Age-appropriate curriculum. CCTV access for parents. Admissions open for Play Group, Nursery, LKG, UKG.", "contact": "1800-200-1234 | www.bachpanpresentschool.com", "bg_color": "#FFF4D6", "border_color": "#F0B400", "size": "large"},
    {"advertiser": "Rajasthan GK 2027", "tagline": "Complete Guide for RPSC Exams", "body": "Covers RPSC RAS, RPSC 2nd Grade, Patwari, Police Constable. Latest current affairs till September 2026. By Dr. Om Prakash Jakhar.", "contact": "Available at all leading bookstores", "bg_color": "#E0F2FE", "border_color": "#0284C7", "size": "medium"},
    {"advertiser": "Manipal Hospital", "tagline": "World-Class Heart Care in Jaipur", "body": "Cardiac Cath Lab | 24x7 Emergency | Cashless Insurance. Dr. Rakesh Kapoor, Sr. Cardiologist (30+ yrs exp). Free OPD consultation every Wednesday.", "contact": "Manipal Hospital, Vidhyadhar Nagar | 0141-222-3333", "bg_color": "#FEF3C7", "border_color": "#DC2626", "size": "small"},
    {"advertiser": "Allen Career Institute", "tagline": "JEE 2027 Toppers' Choice", "body": "25,000+ selections in JEE Main 2026. 4-year classroom program for Class IX students. Scholarships up to 90% available.", "contact": "ALLEN Jaipur: 0141-404-4444 | www.allen.ac.in", "bg_color": "#FEE2E2", "border_color": "#B91C1C", "size": "small"},
]


def get_feature_articles() -> list[dict]:
    return FEATURES

def get_medium_articles() -> list[dict]:
    return MEDIUM_ARTICLES

def get_briefs(n: int = 8) -> list[dict]:
    return BRIEFS[:n]

def get_ticker_items(n: int = 6) -> list[str]:
    return TICKER_ITEMS[:n]

def get_classifieds(n: int = 8) -> list[dict]:
    return CLASSIFIEDS[:n]

def get_ads(size: str | None = None) -> list[dict]:
    if size:
        return [a for a in ADS if a["size"] == size]
    return ADS

# ============= NEW CONTENT TYPES =============

OPINION_COLUMNS = [
    {"author": "Editorial Board", "author_title": "Editorial", "headline": "A Bill That Tests Democratic Fibre", "body": "The passage of the Anti-Defection Amendment Bill by a comfortable margin in the Rajasthan Assembly marks a turning point in the state's political culture. The bill, which extends disqualification from six to ten years, sends an unambiguous message to elected representatives: the mandate of the voter is not a tradable commodity. However, the walkout by the principal opposition raises legitimate concerns about whether the bill's provisions stifle internal party dissent. The true test of any anti-defection law lies not in its severity but in its impartial application. The Speaker, as the adjudicating authority, must demonstrate that the law applies equally to treasury and opposition benches alike."},
    {"author": "Priya Sharma", "author_title": "Senior Correspondent", "headline": "Solar Sunrise or Mirage?", "body": "The Rs 52,000 crore investment commitment secured at the Solar Rajasthan Summit is staggering by any measure. But beneath the headline numbers lie questions that deserve scrutiny. The tariff of Rs 2.75 per unit is predicated on assumptions about land acquisition that may not hold in districts with active pastoral communities. The promise of 18,000 jobs is welcome, but how many will go to locally trained technicians versus imported labour? The real challenge will come in year three, when the first plants come online and the grid must absorb 28,000 MW of intermittent power."},
    {"author": "Anil Mehta", "author_title": "Sports Editor", "headline": "The Brisbane Miracle", "body": "There are victories and then there are victories that redefine a generation. India's chase of 328 at the Gabba belongs in the latter category. Australia had not lost a Test at this venue since 1988. No visiting team had chased more than 236 here in the last decade. What Rishabh Pant achieved was not merely a cricket innings. It was a statement that Indian cricket has moved beyond the era of cautious survival. Ajinkya Rahane's calm leadership proved that aggression need not be loud."},
]

MATCH_SCORES = [
    {"sport": "CRICKET", "match": "India vs Australia, 4th Test", "venue": "The Gabba, Brisbane", "result": "India won by 3 wickets", "lines": ["Australia 1st inn: 369", "India 1st inn: 336", "Australia 2nd inn: 294", "India 2nd inn: 329/7 (Pant 89*)"], "pom": "Rishabh Pant"},
    {"sport": "CRICKET", "match": "Ranji: Rajasthan vs Mumbai", "venue": "SMS Stadium, Jaipur", "result": "Rajasthan won by 4 wickets", "lines": ["Mumbai 1st inn: 287", "Rajasthan 1st inn: 312", "Mumbai 2nd inn: 193", "Rajasthan 2nd inn: 169/6 (Rathore 78*)"], "pom": "Mahipal Lomror"},
    {"sport": "FOOTBALL", "match": "ISL: Bengaluru vs Kerala", "venue": "Kanteerava Stadium", "result": "Bengaluru won 3-1", "lines": ["Goals: Chhetri 23', 67'", "Sunil 89'", "Luna 45' (Kerala)"], "pom": "Sunil Chhetri"},
]

MARKET_SECTORS = [
    ("Banking", "52,340", "+1.8%"), ("IT", "34,220", "+0.4%"), ("Auto", "18,940", "+2.1%"),
    ("Pharma", "17,560", "+0.8%"), ("Metal", "22,180", "-0.3%"), ("PSU Banks", "14,820", "+2.4%"),
    ("Realty", "8,940", "+1.2%"), ("Energy", "38,670", "+0.6%"), ("FMCG", "42,100", "+0.3%"),
    ("Infra", "9,870", "+1.5%"),
]

COMMODITIES = [
    ("Gold (10g)", "71,200", "+0.4%"), ("Silver (kg)", "82,500", "+0.3%"),
    ("Crude ($/bbl)", "82.40", "-0.6%"), ("Natural Gas", "2.10", "+1.2%"),
    ("Copper ($/t)", "8,420", "+0.5%"), ("Aluminium ($/t)", "2,340", "-0.2%"),
]

CURRENCIES = [
    ("USD/INR", "83.12", "-0.1%"), ("EUR/INR", "90.45", "+0.2%"),
    ("GBP/INR", "106.30", "+0.1%"), ("JPY/INR", "0.555", "-0.3%"),
    ("AED/INR", "22.63", "0.0%"),
]

WEATHER_FORECAST = [
    ("Jaipur", "34/24", "Partly Cloudy"), ("Jodhpur", "36/26", "Sunny"),
    ("Udaipur", "32/23", "Rain Expected"), ("Kota", "35/25", "Humid"),
    ("Ajmer", "33/24", "Clear"), ("Bikaner", "38/27", "Hot"),
    ("Jaisalmer", "39/28", "Very Hot"), ("Alwar", "34/24", "Cloudy"),
]

TV_SCHEDULE = [
    ("06:00", "DD News", "Morning Bulletin"), ("07:00", "ABP News", "Morning Breakfast"),
    ("08:00", "NDTV 24x7", "News Morning"), ("12:00", "Zee News", "Midday News"),
    ("18:00", "Republic", "Evening Debate"), ("20:00", "India TV", "Aaj Ki Baat"),
    ("21:00", "DD National", "Prime Time"), ("22:00", "WION", "Global News"),
]

EVENTS_LISTING = [
    "Jaipur Lit Festival: Jan 22-26, Diggi Palace. Free entry.",
    "Rajasthan International Film Festival: Aug 12-16, Manipal Univ.",
    "Pushkar Camel Fair: Nov 15-23, Pushkar Lake.",
    "Jaipur Art Summit: Oct 10-14, Birla Auditorium.",
    "World Sufi Music Festival: Feb 12-14, Amber Fort.",
    "Rajasthan Day celebrations: Mar 30, SMS Stadium.",
]

def get_opinion_columns() -> list[dict]: return OPINION_COLUMNS
def get_match_scores() -> list[dict]: return MATCH_SCORES
def get_market_sectors() -> list: return MARKET_SECTORS
def get_commodities() -> list: return COMMODITIES
def get_currencies() -> list: return CURRENCIES
def get_weather_forecast() -> list: return WEATHER_FORECAST
def get_tv_schedule() -> list: return TV_SCHEDULE
def get_events_listing() -> list: return EVENTS_LISTING

# Legacy compat
ARTICLES = FEATURES + MEDIUM_ARTICLES
def get_lead_stories(n: int = 3) -> list[dict]:
    priority_order = {"breaking": 0, "urgent": 1, "standard": 2}
    sorted_articles = sorted(ARTICLES, key=lambda a: priority_order.get(a["priority"], 3))
    return sorted_articles[:n]
def get_articles_by_category(category: str) -> list[dict]:
    return [a for a in ARTICLES if a.get("category") == category]
def get_all_articles() -> list[dict]:
    return ARTICLES
