"""Place-name lookup tables used by the cleaning pipeline.

The raw file mixes countries, regions, islands and one city ("Amsterdam").
Each raw label is mapped to:
    * a standard country name (used for grouping and display),
    * an ISO-3166 alpha-3 code (used by the Plotly world map),
    * a broad world region (used for filters and region-level summaries).

Keeping these tables in one module makes every naming decision easy to review
and keeps clean_data.py short.
"""

# raw label -> standard country name ------------------------------------------
# Only labels that need changing are listed; anything not listed is kept as is.
RENAME = {
    # manufacturer locations
    "Amsterdam": "Netherlands",          # a city, not a country
    "Scotland": "United Kingdom",        # constituent countries of the U.K.
    "Wales": "United Kingdom",
    "U.K.": "United Kingdom",
    "U.S.A.": "United States",
    "U.A.E.": "United Arab Emirates",
    # bean origins
    "Sao Tome": "Sao Tome and Principe",
    "Principe": "Sao Tome and Principe",
    "Sao Tome & Principe": "Sao Tome and Principe",
    "Sulawesi": "Indonesia",             # Indonesian islands
    "Sumatra": "Indonesia",
    "Trinidad": "Trinidad and Tobago",   # two islands, one country
    "Tobago": "Trinidad and Tobago",
    "Burma": "Myanmar",
    "Ivory Coast": "Cote d'Ivoire",
    "Congo": "Republic of the Congo",
    "DR Congo": "Democratic Republic of the Congo",
    "St. Lucia": "Saint Lucia",
    "St.Vincent-Grenadines": "Saint Vincent and the Grenadines",
}

# standard country name -> (ISO-3, world region) -------------------------------
COUNTRY_INFO = {
    # Africa
    "Cameroon": ("CMR", "Africa"),
    "Cote d'Ivoire": ("CIV", "Africa"),
    "Democratic Republic of the Congo": ("COD", "Africa"),
    "Gabon": ("GAB", "Africa"),
    "Ghana": ("GHA", "Africa"),
    "Liberia": ("LBR", "Africa"),
    "Madagascar": ("MDG", "Africa"),
    "Nigeria": ("NGA", "Africa"),
    "Republic of the Congo": ("COG", "Africa"),
    "Sao Tome and Principe": ("STP", "Africa"),
    "Sierra Leone": ("SLE", "Africa"),
    "South Africa": ("ZAF", "Africa"),
    "Tanzania": ("TZA", "Africa"),
    "Togo": ("TGO", "Africa"),
    "Uganda": ("UGA", "Africa"),
    # Caribbean
    "Cuba": ("CUB", "Caribbean"),
    "Dominican Republic": ("DOM", "Caribbean"),
    "Grenada": ("GRD", "Caribbean"),
    "Haiti": ("HTI", "Caribbean"),
    "Jamaica": ("JAM", "Caribbean"),
    "Martinique": ("MTQ", "Caribbean"),
    "Puerto Rico": ("PRI", "Caribbean"),
    "Saint Lucia": ("LCA", "Caribbean"),
    "Saint Vincent and the Grenadines": ("VCT", "Caribbean"),
    "Trinidad and Tobago": ("TTO", "Caribbean"),
    # Central America & Mexico
    "Belize": ("BLZ", "Central America & Mexico"),
    "Costa Rica": ("CRI", "Central America & Mexico"),
    "El Salvador": ("SLV", "Central America & Mexico"),
    "Guatemala": ("GTM", "Central America & Mexico"),
    "Honduras": ("HND", "Central America & Mexico"),
    "Mexico": ("MEX", "Central America & Mexico"),
    "Nicaragua": ("NIC", "Central America & Mexico"),
    "Panama": ("PAN", "Central America & Mexico"),
    # South America
    "Argentina": ("ARG", "South America"),
    "Bolivia": ("BOL", "South America"),
    "Brazil": ("BRA", "South America"),
    "Chile": ("CHL", "South America"),
    "Colombia": ("COL", "South America"),
    "Ecuador": ("ECU", "South America"),
    "Peru": ("PER", "South America"),
    "Suriname": ("SUR", "South America"),
    "Venezuela": ("VEN", "South America"),
    # Asia
    "China": ("CHN", "Asia"),
    "India": ("IND", "Asia"),
    "Indonesia": ("IDN", "Asia"),
    "Israel": ("ISR", "Asia"),
    "Japan": ("JPN", "Asia"),
    "Malaysia": ("MYS", "Asia"),
    "Myanmar": ("MMR", "Asia"),
    "Philippines": ("PHL", "Asia"),
    "Singapore": ("SGP", "Asia"),
    "South Korea": ("KOR", "Asia"),
    "Sri Lanka": ("LKA", "Asia"),
    "Taiwan": ("TWN", "Asia"),
    "Thailand": ("THA", "Asia"),
    "United Arab Emirates": ("ARE", "Asia"),
    "Vietnam": ("VNM", "Asia"),
    # Oceania
    "Australia": ("AUS", "Oceania"),
    "Fiji": ("FJI", "Oceania"),
    "New Zealand": ("NZL", "Oceania"),
    "Papua New Guinea": ("PNG", "Oceania"),
    "Samoa": ("WSM", "Oceania"),
    "Solomon Islands": ("SLB", "Oceania"),
    "Vanuatu": ("VUT", "Oceania"),
    # North America
    "Canada": ("CAN", "North America"),
    "United States": ("USA", "North America"),
    # Europe
    "Austria": ("AUT", "Europe"),
    "Belgium": ("BEL", "Europe"),
    "Czech Republic": ("CZE", "Europe"),
    "Denmark": ("DNK", "Europe"),
    "Finland": ("FIN", "Europe"),
    "France": ("FRA", "Europe"),
    "Germany": ("DEU", "Europe"),
    "Hungary": ("HUN", "Europe"),
    "Iceland": ("ISL", "Europe"),
    "Ireland": ("IRL", "Europe"),
    "Italy": ("ITA", "Europe"),
    "Lithuania": ("LTU", "Europe"),
    "Netherlands": ("NLD", "Europe"),
    "Norway": ("NOR", "Europe"),
    "Poland": ("POL", "Europe"),
    "Portugal": ("PRT", "Europe"),
    "Russia": ("RUS", "Europe"),
    "Spain": ("ESP", "Europe"),
    "Sweden": ("SWE", "Europe"),
    "Switzerland": ("CHE", "Europe"),
    "United Kingdom": ("GBR", "Europe"),
}

# Countries too small to appear in the 1:110m outlines -> (lat, lon) for a dot marker
SMALL_COUNTRY_POINTS = {
    "STP": (0.25, 6.60),      # Sao Tome and Principe
    "GRD": (12.12, -61.68),   # Grenada
    "MTQ": (14.64, -61.02),   # Martinique
    "LCA": (13.91, -60.98),   # Saint Lucia
    "VCT": (13.25, -61.20),   # Saint Vincent and the Grenadines
    "SGP": (1.35, 103.82),    # Singapore
    "WSM": (-13.76, -172.10), # Samoa
}
