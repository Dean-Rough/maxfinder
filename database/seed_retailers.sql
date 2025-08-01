-- Seed UK retailers into the database
INSERT INTO retailers (name, domain, scraper_class) VALUES
-- Tier 1 - Major Chains
('Size?', 'size.co.uk', 'SizeUKScraper'),
('JD Sports', 'jdsports.co.uk', 'JDSportsScraper'),
('Footlocker', 'footlocker.co.uk', 'FootlockerScraper'),
('Office', 'office.co.uk', 'OfficeScraper'),
('Schuh', 'schuh.co.uk', 'SchuhScraper'),
('ASOS', 'asos.com', 'ASOSScraper'),

-- Tier 2 - Premium/Department
('End Clothing', 'endclothing.com', 'EndClothingScraper'),
('Selfridges', 'selfridges.com', 'SelfridgesScraper'),
('Harvey Nichols', 'harveynichols.com', 'HarveyNicholsScraper'),
('John Lewis', 'johnlewis.com', 'JohnLewisScraper'),
('House of Fraser', 'houseoffraser.co.uk', 'HouseOfFraserScraper'),
('Very', 'very.co.uk', 'VeryScraper'),
('Zalando UK', 'zalando.co.uk', 'ZalandoUKScraper'),
('Urban Outfitters', 'urbanoutfitters.com', 'UrbanOutfittersScraper'),

-- Tier 3 - Sneaker Specialists
('Offspring', 'offspring.co.uk', 'OffspringScraper'),
('Hanon Shop', 'hanon-shop.com', 'HanonShopScraper'),
('Wellgosh', 'wellgosh.com', 'WellgoshScraper'),
('Crooked Tongues', 'crookedtongues.com', 'CrookedTonguesScraper'),
('Size? Previews', 'size.co.uk/previews', 'SizePreviewsScraper'),
('Good as Gold', 'goodasgold.co.nz', 'GoodAsGoldScraper'),
('Aphrodite1994', 'aphrodite1994.com', 'Aphrodite1994Scraper'),
('Supereight Studio', 'supereightstudio.com', 'SupereightStudioScraper'),
('Pro:Direct', 'prodirectselect.com', 'ProDirectScraper'),
('Footasylum', 'footasylum.com', 'FootasylumScraper'),
('Naked CPH UK', 'nakedcph.com', 'NakedCPHScraper'),
('Courir UK', 'courir.co.uk', 'CourirUKScraper'),

-- Tier 4 - Streetwear/Independent
('Article', 'articlestore.co.uk', 'ArticleScraper'),
('Hipstore', 'hipstore.co.uk', 'HipstoreScraper'),
('Present London', 'presentlondon.com', 'PresentLondonScraper'),
('Machine-A', 'machine-a.com', 'MachineAScraper'),
('Goodhood', 'goodhoodstore.com', 'GoodhoodScraper'),
('Choice Store', 'choicestore.co.uk', 'ChoiceStoreScraper'),
('Palace', 'palaceskateboards.com', 'PalaceScraper'),
('Stuarts London', 'stuartslondon.com', 'StuartsLondonScraper'),
('Tower London', 'towerlondon.com', 'TowerLondonScraper'),
('Livestock UK', 'deadstock.ca', 'LivestockUKScraper'),

-- Tier 5 - Regional/Boutiques
('Cricket Liverpool', 'cricket.co.uk', 'CricketScraper'),
('Tessuti', 'tessuti.co.uk', 'TessutiScraper'),
('USC', 'usc.co.uk', 'USCScraper'),
('Bank Fashion', 'bankfashion.co.uk', 'BankFashionScraper'),
('Scotts Menswear', 'scottsmenswear.com', 'ScottsMenswearScraper'),
('Flannels', 'flannels.com', 'FlannelsScraper'),
('Panache', 'panacheonline.co.uk', 'PanacheScraper'),
('Natterjacks', 'natterjacks.com', 'NatterjacksScraper'),

-- Tier 6 - Discount/Outlet
('TK Maxx', 'tkmaxx.com', 'TKMaxxScraper'),
('Sports Direct', 'sportsdirect.com', 'SportsDirectScraper'),
('Allsole', 'allsole.com', 'AllsoleScraper'),
('Get The Label', 'getthelabel.com', 'GetTheLabelScraper'),
('MandM Direct', 'mandmdirect.com', 'MandMDirectScraper'),
('Express Trainers', 'expresstrainers.com', 'ExpressTrainersScraper')

ON CONFLICT (name) DO NOTHING;