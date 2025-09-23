import os
import logging
from typing import List, Dict, Optional

try:
    from google.ads.googleads.client import GoogleAdsClient  # type: ignore
    from google.ads.googleads.errors import GoogleAdsException  # type: ignore
except Exception:  # Library may not be installed yet
    GoogleAdsClient = None  # type: ignore
    GoogleAdsException = Exception  # type: ignore

logger = logging.getLogger(__name__)


class GoogleAdsService:
    """Thin wrapper around Google Ads API for keyword ideas/metrics.

    Falls back to demo data if credentials or library are unavailable.
    """

    def __init__(self):
        self.demo_mode = os.getenv("GOOGLE_ADS_DEMO", "0") == "1"
        self.customer_id = os.getenv("GOOGLE_ADS_CUSTOMER_ID")
        self.login_customer_id = os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID")

        self.language_constant = os.getenv("GOOGLE_ADS_LANGUAGE_CONSTANT", "languageConstants/1000")
        self.geo_target_constants = [
            c.strip() for c in os.getenv("GOOGLE_ADS_GEO_TARGET_CONSTANTS", "geoTargetConstants/2840").split(",") if c.strip()
        ]  # default: United States

        self._client = None
        if not self.demo_mode and GoogleAdsClient is not None:
            try:
                self._client = GoogleAdsClient.load_from_dict(
                    {
                        "developer_token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", ""),
                        "oauth2": {
                            "client_id": os.getenv("GOOGLE_ADS_CLIENT_ID", ""),
                            "client_secret": os.getenv("GOOGLE_ADS_CLIENT_SECRET", ""),
                            "refresh_token": os.getenv("GOOGLE_ADS_REFRESH_TOKEN", ""),
                        },
                        "login_customer_id": self.login_customer_id,
                        "use_proto_plus": True,
                    }
                )
                logger.info("Google Ads client initialized")
            except Exception as e:
                logger.warning(f"Failed to init Google Ads client; falling back to demo. Error: {e}")
                self.demo_mode = True
        else:
            if GoogleAdsClient is None:
                logger.warning("google-ads library not installed; using demo mode")
            if self.demo_mode:
                logger.info("Google Ads demo mode enabled")

    def get_keyword_metrics(self, seed_keywords: List[str]) -> List[Dict]:
        """Return list of {keyword, avg_monthly_searches, competition}.

        Uses KeywordPlanIdeaService.generate_keyword_ideas when available,
        otherwise returns a deterministic demo dataset.
        """
        if not seed_keywords:
            return []

        if self.demo_mode or self._client is None or not self.customer_id:
            # Seed-aware demo: generate related ideas around the first seed keyword
            base = (seed_keywords[0] or "keyword").strip()
            templates = [
                f"best {base} sites",
                f"{base} tips",
                f"{base} strategy",
                f"{base} online",
                f"{base} apps",
                f"how to {base}",
                f"{base} guide",
            ]
            volumes = [240000, 165000, 120000, 90000, 60000, 40000, 30000]
            competitions = ["HIGH", "MEDIUM", "MEDIUM", "HIGH", "MEDIUM", "LOW", "LOW"]

            demo: List[Dict] = []
            for i, idea in enumerate(templates):
                demo.append({
                    "keyword": idea,
                    "avg_monthly_searches": volumes[i],
                    "competition": competitions[i]
                })

            # Also include the original seed with a baseline volume
            if base.lower() not in {d["keyword"].lower() for d in demo}:
                demo.append({"keyword": base, "avg_monthly_searches": 50000, "competition": "HIGH"})

            return demo

        try:
            idea_service = self._client.get_service("KeywordPlanIdeaService")

            request = self._client.get_type("GenerateKeywordIdeasRequest")
            request.customer_id = self.customer_id.replace("-", "")
            request.language = self.language_constant
            request.geo_target_constants.extend(self.geo_target_constants)

            seed = request.keyword_and_url_seed
            seed.keywords.extend(seed_keywords)

            results = idea_service.generate_keyword_ideas(request=request)

            out: List[Dict] = []
            for idea in results:
                metrics = idea.keyword_idea_metrics
                competition_map = {
                    0: "UNSPECIFIED",
                    1: "UNKNOWN",
                    2: "LOW",
                    3: "MEDIUM",
                    4: "HIGH",
                }
                out.append(
                    {
                        "keyword": idea.text,
                        "avg_monthly_searches": int(getattr(metrics, "avg_monthly_searches", 0) or 0),
                        "competition": competition_map.get(int(getattr(metrics, "competition", 0) or 0), "UNKNOWN"),
                    }
                )

            # Deduplicate by keyword and sort by searches desc
            seen = set()
            deduped: List[Dict] = []
            for row in out:
                key = row["keyword"].lower()
                if key in seen:
                    continue
                seen.add(key)
                deduped.append(row)
            deduped.sort(key=lambda r: r.get("avg_monthly_searches", 0), reverse=True)
            return deduped[:25]

        except GoogleAdsException as gae:  # type: ignore
            logger.error(f"Google Ads error: {gae}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error calling Google Ads: {e}")
            return []


