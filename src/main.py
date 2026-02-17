class LangConnect:
    """
    Note: Make sure to have the folder as the working directory.
    """
    import pandas as pd, numpy as np

    def __init__(self):
        pass

    """
    ==========================================================================================
    0. Setting up the data
    ==========================================================================================
    Below are all the required datasets:
        A. Main -> contains the data that creates the choropleth in the map; our central data
        B. Countries -> contains some information of the countries (Name, flag, region)
        C. Languages -> contains information about the country's language and % people speaking it
        D. Coordinates -> contains information of country's coordinates
        Note: B,C, and D are all for creating the popup information.
    """
    
    main = pd.read_csv("data/main_data.csv")
    countries = pd.read_csv("data/flags.csv")
    languages = pd.read_csv("data/language.csv")
    coordinates = pd.read_csv("data/coordinates.csv")


    """
    ==========================================================================================

                                        1. DATA CLEANING

    ==========================================================================================
    ------------------------------------------------------------------------------------------
    A. Preliminary cleaning
        - Remove all unnecessary columns
        - Ensuring all ISO3 Country Codes are uniformed in all dataset 
        (ie. 3-letter all caps, no whitespaces or extra quotation marks)
    ------------------------------------------------------------------------------------------
    """
    # main
    main = main.drop(["col", "cor", "cnl", "cal", "csl", "lpn", "lpa", "bpn", "bpa", "bps"],axis=1)
    main = main[main.iso3_i != main.iso3_j]
    main = main.loc[main['lps'].notnull()]
    
    #print(main["lps"].describe())
    ## create categories for lps values to normalize the data for the map
    def usage_category(lps):
        import pandas as pd,numpy as np
        if pd.isna(lps):
            return np.nan
        elif lps == 0.0:
            return 0
        elif lps > 0 and lps <= 0.08:
            return 0.5
        elif lps <= 0.019:
            return 1
        elif lps <= 0.056:
            return 1.5
        elif lps <= 0.093:
            return 2
        elif lps <= 0.183:
            return 2.5
        elif lps <= 0.273:
            return 3
        elif lps <= 1.6865:
            return 3.5
        else:
            return 4
        
    main["category"] = main["lps"].apply(usage_category)
    
    #lps = main.dropna(axis=0,inplace=True)
    #lps = main["lps"].tolist()
    #print(max(lps))
    #print(min(lps))
    #print(main.head(4))

    ## countries (name, flag, regions)
    countries = countries.drop(["alpha-2","iso_3166-2", "region-code", "sub-region", "sub-region-code", 
                                "intermediate-region-code", "intermediate-region", "country-code"], axis=1)
    countries = countries.replace(np.nan, None)
    countries = countries.loc[countries['alpha-3'].notnull()]
    countries["country"] = countries["country"].replace(to_replace=r'\s?\(+.*\)+', value="", regex=True)
    countries["country"] = countries["country"].str.lower()
    #print(countries["country"].tolist())

    ## languages (official & other languages)
    languages = languages.replace(np.nan, None)
    #print(languages.head(5))

    ## coordinates
    coordinates = coordinates.drop(["Alpha-2 code", "Numeric code"], axis=1)
    coordinates = coordinates.replace(np.nan, None)
    coordinates["Alpha-3 code"] = coordinates["Alpha-3 code"].str.replace('"', '')
    coordinates["Alpha-3 code"] = coordinates["Alpha-3 code"].str.strip()
    coordinates["Latitude (average)"] = coordinates["Latitude (average)"].str.replace('"', '')
    coordinates["Latitude (average)"] = coordinates["Latitude (average)"].str.strip()
    coordinates["Longitude (average)"] = coordinates["Longitude (average)"].str.replace('"', '')
    coordinates["Longitude (average))"] = coordinates["Longitude (average)"].str.strip()

    #print(coordinates.head(5))
    """
    ------------------------------------------------------------------------------------------
    B. Match Data
        These data came from different sources. I want to ensure that all the data will have 
        the same countries in their data and remove ones that are unavailable in at least one
        of the data. 
    ------------------------------------------------------------------------------------------
    B.1. Collect all country codes within each data set
    ------------------------------------------------------------------------------------------
    """
    # input all the country codes from the main file
    country_code = []

    for code in main["iso3_i"]:
        if code not in country_code:
            country_code.append(code)
    

    #print(f"main file has {len(country_code)} count; with the first 5 being {country_code[:5]}")

    # input all the country codes from the country file
    country_code_flag = []
    
    for code in countries["alpha-3"]:
        if code not in country_code_flag:
            country_code_flag.append(code)
    #print(f"flag file has {len(country_code_flag)} count; with the first 5 being {country_code_flag[:5]}")

    # input all the country codes from the language file
    country_code_lang = []

    for code in languages["CountryCode"]:
        if code not in country_code_lang:
            country_code_lang.append(code)
    #print(f"language file has {len(country_code_lang)} count; with the first 5 being {country_code_lang[:5]}")

    # input all the country codes from the coordinates file
    country_code_coord = []

    for code in coordinates["Alpha-3 code"]:
        if code not in country_code_coord:
            country_code_coord.append(code)
    #print(f"coordinates file has {len(country_code_coord)} count; with the first 5 being {country_code_coord[:5]}")

    """
    ------------------------------------------------------------------------------------------
    B.2. Remove countries that aren't available in all of the dataset.
    ------------------------------------------------------------------------------------------
    """
    # main
    for code in country_code:
        #print(f"check {code} in main")
        if code not in country_code_lang:
            main.drop(main[main["iso3_i"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in lang")
        elif code not in country_code_flag:
            main.drop(main[main["iso3_i"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in flag")
        elif code not in country_code_coord:
            main.drop(main[main["iso3_i"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in coord")

    # flag
    for code in country_code_lang:
        #print(f"check {code} in flag")
        if code not in country_code:
            languages.drop(languages[languages["CountryCode"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in main")
        elif code not in country_code_flag:
            languages.drop(languages[languages["CountryCode"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in flag")
        elif code not in country_code_coord:
            languages.drop(languages[languages["CountryCode"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in coord")
        

    # language
    for code in country_code_flag:
        #print(f"check {code} in lang")
        if code not in country_code:
            countries.drop(countries[countries["alpha-3"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in main")
        elif code not in country_code_lang:
            countries.drop(countries[countries["alpha-3"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in lang")
        elif code not in country_code_coord:
            countries.drop(countries[countries["alpha-3"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in coord")
        if code == None:
            countries.drop(countries[countries["alpha-3"] == None].index, axis=0, inplace=True)
            print(f"success! deleted none")


    # coordinates
    for code in country_code_coord:
        #print(f"check {code} in coord")
        if code not in country_code:
            coordinates.drop(coordinates[coordinates["Alpha-3 code"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in main")
        elif code not in country_code_lang:
            coordinates.drop(coordinates[coordinates["Alpha-3 code"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in lang")
        elif code not in country_code_flag:
            coordinates.drop(coordinates[coordinates["Alpha-3 code"] == code].index, axis=0, inplace=True)
            #print(f"success! deleted {code} because it was not in flag")

    """
    ------------------------------------------------------------------------------------------
    B.3. Final check of data
    ------------------------------------------------------------------------------------------
    """
    
    ### check count in flags
    country_code_flag = []

    for code in countries["alpha-3"]:
        #print(f"checking {code} in flags")
        if code not in country_code_flag:
            country_code_flag.append(code)
    #print(f"after cleaning, flag file has {len(country_code_flag)} count; with the first 5 being {country_code_flag[:5]}")

    ### check count the number of countries in languages
    country_code_lang = []

    for code in languages["CountryCode"]:
        #print(f"checking {code} in lang")
        if code not in country_code_lang:
            country_code_lang.append(code)
    #print(f"after cleaning, language file has {len(country_code_lang)} count; with the first 5 being {country_code_lang[:5]}")

    ### check count the number of countries in coordinates
    country_code_coord = []

    for code in coordinates["Alpha-3 code"]:
        #print(f"checking {code} in coord")
        if code not in country_code_coord:
            country_code_coord.append(code)
    #print(f"after cleaning, coordinates file has {len(country_code_coord)} count; with the first 5 being {country_code_coord[:5]}")

    ### check count the number of countries in coordinates
    country_code = []

    for code in main["iso3_i"]:
        #print(f"checking {code} in main")
        if code not in country_code:
            country_code.append(code)
    #print(f"after cleaning, main file has {len(country_code)} count; with the first 5 being {country_code[:5]}")
    

    """
    ==========================================================================================

                                    3. SETTING UP FUNCTIONS

    =================================================================================================
    -------------------------------------------------------------------------------------------------
    The class needs the following function:
    - make_info_html() -> will update/create the html files containing the information of each county
                          location shouldn't be moved to prevent error
    - show_map() -> creates the choropleth map based on user's input, containing a popup showing the
               location of the country. Within the popup, the country's information made in
               make_info() will appear.
    -------------------------------------------------------------------------------------------------
        A. makeinfohtml() -> Set up HTML templates (jinja2)
           Ensures that all html templates are created(or updated). 
           Needs to be done first before calling the website if no html files exist   
    -------------------------------------------------------------------------------------------------
    """
    def make_info_html(self):
        from jinja2 import FileSystemLoader, Environment

        """
        datasets:
            self.countries
            self.languages
        """

        #Setup template location
        env = Environment(loader=FileSystemLoader("country_html/template/"))
        #Get template
        template = env.get_template("base.html")

        # Setup context
        for i, country in self.countries.iterrows():
            """
            data we need:
            - Name of country
            - Flag source
            - Region Name
            - Language
                - Official language (% Population)
                - Other Language (% Population)
            """
            name = country["country"].title()
            if country["image_url"] != None:
                flag = country["image_url"]
            else:
                flag = "https://upload.wikimedia.org/wikipedia/commons/1/19/Unknown_flag.svg"
            region = country["region"]
            code = country["alpha-3"]
            lang_off = []
            lang_oth = []
            for i, language in self.languages.iterrows():
                if country["alpha-3"] == language["CountryCode"]:
                    if language["IsOfficial"] == "T":
                        official = {}
                        official["language"] = language["Language"]
                        official["percentage"] = language["Percentage"]
                        lang_off.append(official)
                        #print(f"appending {official} to lang_off for {name}")
                    if language["IsOfficial"] == "F":
                        other = {}
                        other["language"] = language["Language"]
                        other["percentage"] = language["Percentage"]
                        lang_oth.append(other)
                        #print(f"appending {other} to lang_oth for {name}")
            
            #Checking if variables are good
            #print(f"{code}")
            #print(f"Region: {region}")
            #print(f"Flag link for {name}: {flag}")
            #print(f"Official languages in {name}: {lang_off}")
            #print(f"Other languages in {name}: {lang_oth}")
            #print(f"creating the info for {name}: completed!")
            
            #combine all the info into a dictionary
            info = {"name":name, "code": code, "link": flag, "region":region, 
                    "lang_off":lang_off, "lang_oth": lang_oth}

            #Setup output
            filename = f"country_html/output/{ code.lower() }_info.html"
            content = template.render(info)

            #Make the file
            with open(filename, mode="w", encoding="utf-8") as output:
                output.write(content)
                output.close()


    """
    ------------------------------------------------------------------------------------------
        B. show_map() -> Set up Map (Folium)
         When called out:
         - will prompt up user to input code or the name of country which
         - automatically opens up a website containining choropleth map based on input 
         - prints out some example names of countries and their codes.
         - User can also input "random" for a random country.
    ------------------------------------------------------------------------------------------
    """
    def show_map(self):
        import pandas as pd, folium, webbrowser, branca, random
        from pathlib import Path
        """
        --------------------------------------------------------------------------------------
        B.1. Setup prints + input prompts when calling the function
        --------------------------------------------------------------------------------------
        """
        # Print for explanation
        print(f"========================================================================================\n")
        print(f"                                                                                        \n")
        print(f"                           LANGUAGE PROXIMITY INDEX BETWEEN COUNTRIES                   \n")
        print(f"                                                                                        \n")
        print(f"========================================================================================\n")
        print(f"Please enter a country's name or iso-3 code on the given prompt.\n")
        print(f"for reference: https://en.wikipedia.org/wiki/ISO_3166-1_alpha-3\n")
        print(f"Some examples include:\n - Canada (CAN) \n - Japan (JPN) \n - Spain (ESP)")
        print(f"\n\nOtherwise, type 'random' for a random country!")
        print(f"\nNote: To quit function, input 'Q'.")

        # Input prompt
        prompt = input("Generate map for: ").upper()
        
        #print(f"{prompt} sucess")
        """
        --------------------------------------------------------------------------------------
        B.2. Setup logic
        --------------------------------------------------------------------------------------
        """

        # Base map setup
        m = folium.Map(location=(30, 10), zoom_start=2, tiles="cartodb voyager", world_copy_jump=True)
        
        # Map vector layer
        map_outline = "http://geojson.xyz/naturalearth-3.3.0/ne_50m_admin_0_countries.geojson"
        folium.GeoJson(map_outline).add_to(m)
        
        
        # Setup country-specific variables
        if prompt == "RANDOM":
            ## Pick random country code from list of codes
            c = random.choice(self.country_code)
            print(f"Generating map for country: {c}...")
            
            ## Take data specifically for country c
            ### main data
            c_lps_data = self.main.loc[self.main['iso3_i']== c]
            #print(f"sample: {c_lps_data.head(5)}")
            ### coordinates
            coord = self.coordinates.loc[self.coordinates['Alpha-3 code'] == c]
            #print(f"coordinates: {coord}")
            c_lat = coord.iloc[0,2]
            c_long = coord.iloc[0,3]
            #print(f"this brings {c_lat}, {c_long}")
            c_coord = [c_lat, c_long]
            
            ### html file
            c_html = f"country_html/output/{c.lower()}_info.html"
        #Code input
        elif prompt in self.countries["alpha-3"].tolist():
            print(f"Generating map for: {prompt}...")
            c = self.countries.loc[self.countries["alpha-3"] == prompt]
            c = c["alpha-3"].item()
                
            ## Take data specifically for country c
            ### main data
            c_lps_data = self.main.loc[self.main['iso3_i']== c]
            ### coordinates
            coord = self.coordinates.loc[self.coordinates['Alpha-3 code'] == c]
            c_lat = coord.iloc[0,2]
            c_long = coord.iloc[0,3]
            c_coord = [c_lat, c_long]
            ### html file
            c_html = f"country_html/output/{c.lower()}_info.html"
        
        #Country name input
        elif prompt.lower() in self.countries["country"].tolist():
            prompt = prompt.lower()
            print(f"Generating map for: {prompt.title()}...")
            c = self.countries.loc[self.countries["country"] == prompt]
            c = c["alpha-3"].item()

            ## Take data specifically for country c
            ### main data
            c_lps_data = self.main.loc[self.main['iso3_i']== c]
            ### coordinates
            coord = self.coordinates.loc[self.coordinates['Alpha-3 code'] == c]
            c_lat = coord.iloc[0,2]
            c_long = coord.iloc[0,3]
            c_coord = [c_lat, c_long]
            ### html file
            c_html = f"country_html/output/{c.lower()}_info.html"
        
        elif prompt == "Q":
            return
        else:
            print("\nInvalid input! (Data may also not be available for country) Try again.\n")
            self.show_map()

        ## Add Choropleth
        folium.Choropleth(
            geo_data=map_outline,
            data= c_lps_data,
            columns=["country_j", "category"],
            ##first arg = name of column that will connect with geo_data (vector) -- countries' names 
            ##second arg = name of column with the data you want to show -- lps
            key_on="feature.properties.name",
            bins=[0,0.25,0.5,1,1.25,1.5,2,2.5,3,4],
            fill_color="YlGnBu",
            fill_opacity=0.8,
            line_opacity=0.3,
            nan_fill_color="white",
            legend_name=f"Degree of Linguistic Proximity [Minimal(0) to Significant(4)] between {c.upper()} & other countries",
        ).add_to(m)

        ## popup using Iframe
        with open(c_html, "r") as html:
            iframe = branca.element.IFrame(html=html.read(), width=600, height=400)
            popup = folium.Popup(iframe, max_width=600)
            folium.Marker(
                location=c_coord,
                popup=popup,
                icon=folium.Icon(color="red")
            ).add_to(m)

        ## Save the file into an html file; will save within working directory
        m.save("map.html")

        #Open website
        print("Success!\n")
        path = Path("map.html").resolve()
        webbrowser.open_new(path.as_uri())
        

        #Try again option
        def repeat():
            q = input("Generate another map? (Y/N): ").capitalize()
            if q == "Y":
                self.show_map()
            elif q == "N":
                return
            else:
                print("invalid entry. Please only type in 'Y' or 'N\n")
                repeat()
        repeat()
            