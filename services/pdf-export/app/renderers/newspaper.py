"""Newspaper renderer with 6 GENUINELY DIFFERENT page layouts."""
from __future__ import annotations
from datetime import date
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
from toofan_shared.logging import get_logger
from app.content.news_db import *

log = get_logger(__name__)
TEMPLATE_DIR = Path(__file__).parent / "templates"
TRIM_WIDTH_MM = 216
TRIM_HEIGHT_MM = 356

class NewspaperRenderer:
    def __init__(self):
        self.env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)), autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)

    def render_newspaper(self, city="Jaipur", edition_date=None, num_pages=6) -> Path:
        edition_date = edition_date or date.today()
        today_str = edition_date.strftime("%A, %B %d, %Y")
        pages = self._build_pages(num_pages)
        template = self.env.get_template("newspaper_full.html.j2")
        html = template.render(
            newspaper_name="TOOFAN EXPRESS", tagline="Rajasthan's Most Trusted Daily",
            city=city, edition_date=today_str, pages=pages,
            trim_width_mm=TRIM_WIDTH_MM, trim_height_mm=TRIM_HEIGHT_MM,
            year=edition_date.year, volume=47, num_pages=num_pages, price="Rs 3.00",
        )
        out_dir = Path("/tmp/toofan/newspaper")
        out_dir.mkdir(parents=True, exist_ok=True)
        html_path = out_dir / f"newspaper_{city}_{edition_date.isoformat()}.html"
        html_path.write_text(html, encoding="utf-8")
        pdf_path = out_dir / f"newspaper_{city}_{edition_date.isoformat()}.pdf"
        from weasyprint import HTML
        HTML(filename=str(html_path)).write_pdf(str(pdf_path))
        log.info("newspaper.rendered", city=city, pages=num_pages, path=str(pdf_path))
        return pdf_path

    def _build_pages(self, num_pages):
        features = get_feature_articles()
        mediums = get_medium_articles()
        briefs = get_briefs(16)
        ticker = get_ticker_items(12)
        classifieds = get_classifieds(12)
        ads = get_ads()
        opinions = get_opinion_columns()
        scores = get_match_scores()
        sectors = get_market_sectors()
        commodities = get_commodities()
        currencies = get_currencies()
        weather = get_weather_forecast()
        tv = get_tv_schedule()
        events = get_events_listing()

        # P1: FRONT PAGE
        p1 = {"page_number":1, "is_front_page":True, "layout_type":"front_page", "section":"FRONT PAGE",
            "lead_story":features[0], "side_stories":[features[1], features[2]],
            "must_read_briefs":briefs[0:8], "ticker_items":ticker[0:6],
            "infographic_title":"ANTI-DEFECTION LAW",
            "infographic_rows":[("Bill passed","102-38"),("Debate","7 hrs"),("Disqualify","10 yrs"),("Walkout","Opp."),("Council","Pending"),("Legal","Likely"),("Trust vote","Fri")],
            "pull_quote":features[0]["subhead"], "pull_quote_attr":f'{features[0]["byline"]}, {features[0]["dateline"]}',
            "bottom_ad":ads[0], "sidebar_ad":ads[2], "classifieds":classifieds[0:6]}

        # P2: NATIONAL - two equal features, NO dominant lead, with scorecard + weather
        p2 = {"page_number":2, "is_front_page":False, "layout_type":"national_page", "section":"NATIONAL NEWS",
            "feature_1":features[3], "feature_2":features[4],
            "side_stories":[mediums[0], mediums[1], mediums[2], mediums[3], mediums[4]],
            "must_read_briefs":briefs[0:12], "scores":[scores[0]],
            "weather":weather, "bottom_ad":ads[1], "classifieds":classifieds}

        # P3: BUSINESS - lead + market data tables (sectors, commodities, currencies)
        p3 = {"page_number":3, "is_front_page":False, "layout_type":"business_page", "section":"BUSINESS & ECONOMY",
            "lead_story":features[1], "side_stories":[mediums[2], mediums[3], mediums[4], mediums[5], mediums[0]],
            "sectors":sectors, "commodities":commodities, "currencies":currencies,
            "must_read_briefs":briefs[2:14], "bottom_ad":ads[3], "classifieds":classifieds[2:8]}

        # P4: SPORTS - 3 equal stories with photos + scorecards + stats
        p4 = {"page_number":4, "is_front_page":False, "layout_type":"sports_page", "section":"SPORTS",
            "story_1":features[2], "story_2":mediums[4], "story_3":mediums[5],
            "side_stories":[mediums[0], mediums[1], mediums[2]],
            "scores":scores, "must_read_briefs":briefs[4:16],
            "bottom_ad":ads[0], "classifieds":classifieds[0:6]}

        # P5: CITY - classifieds-dominant + short stories + weather + events
        p5 = {"page_number":5, "is_front_page":False, "layout_type":"city_page", "section":"CITY JAIPUR",
            "lead_story":features[4],
            "side_stories":[mediums[6], mediums[7], mediums[8], mediums[9], mediums[10]],
            "must_read_briefs":briefs[6:16],
            "weather":weather, "events":events,
            "classifieds":classifieds, "bottom_ad":ads[2]}

        # P6: EDITORIAL/WORLD - opinion columns + world news + letters + TV schedule
        p6 = {"page_number":6, "is_front_page":False, "layout_type":"editorial_page", "section":"EDITORIAL & WORLD",
            "opinions":opinions,
            "lead_story":features[5], "side_stories":[mediums[10], mediums[11]],
            "must_read_briefs":briefs[10:16],
            "tv_schedule":tv, "classifieds":classifieds[4:10],
            "bottom_ad":ads[1]}

        return [p1, p2, p3, p4, p5, p6][:num_pages]

_renderer = None
def get_newspaper_renderer():
    global _renderer
    if _renderer is None: _renderer = NewspaperRenderer()
    return _renderer
