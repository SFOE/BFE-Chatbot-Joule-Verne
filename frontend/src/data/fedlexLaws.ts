// Laws synced from Fedlex into the legislation knowledge base.
// Keep in sync with LAWS in prometheon-workload-jouleverne-dev/lambda-fedlex-sync/lambda.py.
// Titles, abbreviations and links per language come from Fedlex (jolux:title / titleShort).
// A language entry only exists when Fedlex provides that version (EN is partial); the UI
// falls back to the German entry otherwise.
export type LawLang = 'de' | 'fr' | 'it' | 'en'

export interface FedlexLawText {
  title: string
  abbrev: string
  url: string
}

export interface FedlexLaw {
  sr: string
  de: FedlexLawText
  fr?: FedlexLawText
  it?: FedlexLawText
  en?: FedlexLawText
}

export const FEDLEX_LAWS: FedlexLaw[] = [
  {
    sr: '730.0',
    de: { title: 'Energiegesetz', abbrev: 'EnG', url: 'https://www.fedlex.admin.ch/eli/cc/2017/762/de' },
    fr: { title: 'Loi sur l\'énergie', abbrev: 'LEne', url: 'https://www.fedlex.admin.ch/eli/cc/2017/762/fr' },
    it: { title: 'Legge federale sull\'energia', abbrev: 'LEne', url: 'https://www.fedlex.admin.ch/eli/cc/2017/762/it' },
  },
  {
    sr: '730.01',
    de: { title: 'Energieverordnung', abbrev: 'EnV', url: 'https://www.fedlex.admin.ch/eli/cc/2017/763/de' },
    fr: { title: 'Ordonnance sur l\'énergie', abbrev: 'OEne', url: 'https://www.fedlex.admin.ch/eli/cc/2017/763/fr' },
    it: { title: 'Ordinanza sull\'energia', abbrev: 'OEn', url: 'https://www.fedlex.admin.ch/eli/cc/2017/763/it' },
  },
  {
    sr: '730.02',
    de: { title: 'Energieeffizienzverordnung', abbrev: 'EnEV', url: 'https://www.fedlex.admin.ch/eli/cc/2017/765/de' },
    fr: { title: 'Ordonnance sur les exigences relatives à l\'efficacité énergétique d\'installations, de véhicules et d\'appareils fabriqués en série', abbrev: 'OEEE', url: 'https://www.fedlex.admin.ch/eli/cc/2017/765/fr' },
    it: { title: 'Ordinanza concernente le esigenze per l\'efficienza energetica di impianti, veicoli e apparecchi prodotti in serie', abbrev: 'OEEne', url: 'https://www.fedlex.admin.ch/eli/cc/2017/765/it' },
  },
  {
    sr: '730.03',
    de: { title: 'Energieförderungsverordnung', abbrev: 'EnFV', url: 'https://www.fedlex.admin.ch/eli/cc/2017/766/de' },
    fr: { title: 'Ordonnance sur l\'encouragement de la production d\'électricité issue d\'énergies renouvelables', abbrev: 'OEneR', url: 'https://www.fedlex.admin.ch/eli/cc/2017/766/fr' },
    it: { title: 'Ordinanza sulla promozione della produzione di elettricità generata a partire da energie rinnovabili', abbrev: 'OPEn', url: 'https://www.fedlex.admin.ch/eli/cc/2017/766/it' },
  },
  {
    sr: '730.010.1',
    de: { title: 'UVEK-Verordnung über den Herkunftsnachweis und die Stromkennzeichnung', abbrev: 'HKSV', url: 'https://www.fedlex.admin.ch/eli/cc/2017/764/de' },
    fr: { title: 'Ordonnance du DETEC sur la garantie d\'origine et le marquage de l\'électricité', abbrev: 'OGOM', url: 'https://www.fedlex.admin.ch/eli/cc/2017/764/fr' },
    it: { title: 'Ordinanza del DATEC sulla garanzia di origine e l\'etichettatura dell\'elettricità', abbrev: 'OGOE', url: 'https://www.fedlex.admin.ch/eli/cc/2017/764/it' },
  },
  {
    sr: '734.0',
    de: { title: 'Elektrizitätsgesetz', abbrev: 'EleG', url: 'https://www.fedlex.admin.ch/eli/cc/19/259_252_257/de' },
    fr: { title: 'Loi fédérale concernant les installations électriques à faible et à fort courant', abbrev: 'LIE', url: 'https://www.fedlex.admin.ch/eli/cc/19/259_252_257/fr' },
    it: { title: 'Legge federale concernente gli impianti elettrici a corrente forte e a corrente debole', abbrev: 'LIE', url: 'https://www.fedlex.admin.ch/eli/cc/19/259_252_257/it' },
  },
  {
    sr: '734.7',
    de: { title: 'Stromversorgungsgesetz', abbrev: 'StromVG', url: 'https://www.fedlex.admin.ch/eli/cc/2007/418/de' },
    fr: { title: 'Loi sur l\'approvisionnement en électricité', abbrev: 'LApEl', url: 'https://www.fedlex.admin.ch/eli/cc/2007/418/fr' },
    it: { title: 'Legge sull\'approvvigionamento elettrico', abbrev: 'LAEl', url: 'https://www.fedlex.admin.ch/eli/cc/2007/418/it' },
  },
  {
    sr: '734.71',
    de: { title: 'Stromversorgungsverordnung', abbrev: 'StromVV', url: 'https://www.fedlex.admin.ch/eli/cc/2008/226/de' },
    fr: { title: 'Ordonnance sur l\'approvisionnement en électricité', abbrev: 'OApEl', url: 'https://www.fedlex.admin.ch/eli/cc/2008/226/fr' },
    it: { title: 'Ordinanza sull\'approvvigionamento elettrico', abbrev: 'OAEl', url: 'https://www.fedlex.admin.ch/eli/cc/2008/226/it' },
  },
  {
    sr: '734.722',
    de: { title: 'Winterreserveverordnung', abbrev: 'WResV', url: 'https://www.fedlex.admin.ch/eli/cc/2023/43/de' },
    fr: { title: 'Ordonnance sur l’instauration d’une réserve d’électricité pour l’hiver', abbrev: 'OIRH', url: 'https://www.fedlex.admin.ch/eli/cc/2023/43/fr' },
    it: { title: 'Ordinanza sulla costituzione di una riserva di energia elettrica per l’inverno', abbrev: 'OREI', url: 'https://www.fedlex.admin.ch/eli/cc/2023/43/it' },
  },
  {
    sr: '721.80',
    de: { title: 'Wasserrechtsgesetz', abbrev: 'WRG', url: 'https://www.fedlex.admin.ch/eli/cc/33/189_191_191/de' },
    fr: { title: 'Loi fédérale sur l\'utilisation des forces hydrauliques', abbrev: 'LFH', url: 'https://www.fedlex.admin.ch/eli/cc/33/189_191_191/fr' },
    it: { title: 'Legge federale sull\'utilizzazione delle forze idriche', abbrev: 'LUFI', url: 'https://www.fedlex.admin.ch/eli/cc/33/189_191_191/it' },
  },
  {
    sr: '721.801',
    de: { title: 'Wasserrechtsverordnung', abbrev: 'WRV', url: 'https://www.fedlex.admin.ch/eli/cc/2000/122/de' },
    fr: { title: 'Ordonnance sur l\'utilisation des forces hydrauliques', abbrev: 'OFH', url: 'https://www.fedlex.admin.ch/eli/cc/2000/122/fr' },
    it: { title: 'Ordinanza sull\'utilizzazione delle forze idriche', abbrev: 'OUFI', url: 'https://www.fedlex.admin.ch/eli/cc/2000/122/it' },
  },
  {
    sr: '721.101',
    de: { title: 'Stauanlagengesetz', abbrev: 'StAG', url: 'https://www.fedlex.admin.ch/eli/cc/2012/703/de' },
    fr: { title: 'Loi fédérale sur les ouvrages d\'accumulation', abbrev: 'LOA', url: 'https://www.fedlex.admin.ch/eli/cc/2012/703/fr' },
    it: { title: 'Legge federale sugli impianti di accumulazione', abbrev: 'LImA', url: 'https://www.fedlex.admin.ch/eli/cc/2012/703/it' },
    en: { title: 'Federal Act on Water Retaining Facilities', abbrev: 'WRFA', url: 'https://www.fedlex.admin.ch/eli/cc/2012/703/en' },
  },
  {
    sr: '721.101.1',
    de: { title: 'Stauanlagenverordnung', abbrev: 'StAV', url: 'https://www.fedlex.admin.ch/eli/cc/2022/821/de' },
    fr: { title: 'Ordonnance sur les ouvrages d’accumulation', abbrev: 'OSOA', url: 'https://www.fedlex.admin.ch/eli/cc/2022/821/fr' },
    it: { title: 'Ordinanza sugli impianti di accumulazione', abbrev: 'OImA', url: 'https://www.fedlex.admin.ch/eli/cc/2022/821/it' },
    en: { title: 'Water Retaining Facilities Ordinance', abbrev: 'WRFO', url: 'https://www.fedlex.admin.ch/eli/cc/2022/821/en' },
  },
  {
    sr: '732.1',
    de: { title: 'Kernenergiegesetz', abbrev: 'KEG', url: 'https://www.fedlex.admin.ch/eli/cc/2004/723/de' },
    fr: { title: 'Loi sur l\'énergie nucléaire', abbrev: 'LENu', url: 'https://www.fedlex.admin.ch/eli/cc/2004/723/fr' },
    it: { title: 'Legge federale sull\'energia nucleare', abbrev: 'LENu', url: 'https://www.fedlex.admin.ch/eli/cc/2004/723/it' },
    en: { title: 'Nuclear Energy Act', abbrev: 'NEA', url: 'https://www.fedlex.admin.ch/eli/cc/2004/723/en' },
  },
  {
    sr: '732.11',
    de: { title: 'Kernenergieverordnung', abbrev: 'KEV', url: 'https://www.fedlex.admin.ch/eli/cc/2005/68/de' },
    fr: { title: 'Ordonnance sur l\'énergie nucléaire', abbrev: 'OENu', url: 'https://www.fedlex.admin.ch/eli/cc/2005/68/fr' },
    it: { title: 'Ordinanza sull\'energia nucleare', abbrev: 'OENu', url: 'https://www.fedlex.admin.ch/eli/cc/2005/68/it' },
    en: { title: 'Nuclear Energy Ordinance', abbrev: 'NEO', url: 'https://www.fedlex.admin.ch/eli/cc/2005/68/en' },
  },
  {
    sr: '641.71',
    de: { title: 'Bundesgesetz über die Reduktion der CO2-Emissionen', abbrev: 'CO2-Gesetz', url: 'https://www.fedlex.admin.ch/eli/cc/2012/855/de' },
    fr: { title: 'Loi fédérale sur la réduction des émissions de CO₂', abbrev: 'Loi sur le CO₂', url: 'https://www.fedlex.admin.ch/eli/cc/2012/855/fr' },
    it: { title: 'Legge federale sulla riduzione delle emissioni di CO₂', abbrev: 'Legge sul CO₂', url: 'https://www.fedlex.admin.ch/eli/cc/2012/855/it' },
    en: { title: 'Federal Act on the Reduction of CO₂ Emissions', abbrev: 'CO₂ Act', url: 'https://www.fedlex.admin.ch/eli/cc/2012/855/en' },
  },
  {
    sr: '641.711',
    de: { title: 'Verordnung über die Reduktion der CO2-Emissionen', abbrev: 'CO2-Verordnung', url: 'https://www.fedlex.admin.ch/eli/cc/2012/856/de' },
    fr: { title: 'Ordonnance sur la réduction des émissions de CO₂', abbrev: 'Ordonnance sur le CO₂', url: 'https://www.fedlex.admin.ch/eli/cc/2012/856/fr' },
    it: { title: 'Ordinanza sulla riduzione delle emissioni di CO₂', abbrev: 'Ordinanza sul CO₂', url: 'https://www.fedlex.admin.ch/eli/cc/2012/856/it' },
    en: { title: 'Ordinance for the Reduction of CO₂ Emissions', abbrev: 'CO₂ Ordinance', url: 'https://www.fedlex.admin.ch/eli/cc/2012/856/en' },
  },
  {
    sr: '101',
    de: { title: 'Bundesverfassung der Schweizerischen Eidgenossenschaft', abbrev: 'BV', url: 'https://www.fedlex.admin.ch/eli/cc/1999/404/de' },
    fr: { title: 'Constitution fédérale de la Confédération suisse', abbrev: 'Cst.', url: 'https://www.fedlex.admin.ch/eli/cc/1999/404/fr' },
    it: { title: 'Costituzione federale della Confederazione Svizzera', abbrev: 'Cost.', url: 'https://www.fedlex.admin.ch/eli/cc/1999/404/it' },
    en: { title: 'Federal Constitution of the Swiss Confederation', abbrev: 'Cst.', url: 'https://www.fedlex.admin.ch/eli/cc/1999/404/en' },
  },
  {
    sr: '170.32',
    de: { title: 'Bundesgesetz über die Verantwortlichkeit des Bundes sowie seiner Behördenmitglieder und Beamten', abbrev: 'VG', url: 'https://www.fedlex.admin.ch/eli/cc/1958/1413_1483_1489/de' },
    fr: { title: 'Loi fédérale sur la responsabilité de la Confédération, des membres de ses autorités et de ses fonctionnaires', abbrev: 'LRCF', url: 'https://www.fedlex.admin.ch/eli/cc/1958/1413_1483_1489/fr' },
    it: { title: 'Legge federale su la responsabilità della Confederazione, dei membri delle autorità federali e dei funzionari federali', abbrev: 'LResp', url: 'https://www.fedlex.admin.ch/eli/cc/1958/1413_1483_1489/it' },
  },
  {
    sr: '172.021',
    de: { title: 'Bundesgesetz über das Verwaltungsverfahren', abbrev: 'VwVG', url: 'https://www.fedlex.admin.ch/eli/cc/1969/737_757_755/de' },
    fr: { title: 'Loi fédérale sur la procédure administrative', abbrev: 'PA', url: 'https://www.fedlex.admin.ch/eli/cc/1969/737_757_755/fr' },
    it: { title: 'Legge federale sulla procedura amministrativa', abbrev: 'PA', url: 'https://www.fedlex.admin.ch/eli/cc/1969/737_757_755/it' },
    en: { title: 'Federal Act on Administrative Procedure', abbrev: 'APA', url: 'https://www.fedlex.admin.ch/eli/cc/1969/737_757_755/en' },
  },
  {
    sr: '172.010',
    de: { title: 'Regierungs- und Verwaltungsorganisationsgesetz', abbrev: 'RVOG', url: 'https://www.fedlex.admin.ch/eli/cc/1997/2022_2022_2022/de' },
    fr: { title: 'Loi sur l\'organisation du gouvernement et de l\'administration', abbrev: 'LOGA', url: 'https://www.fedlex.admin.ch/eli/cc/1997/2022_2022_2022/fr' },
    it: { title: 'Legge sull\'organizzazione del Governo e dell\'Amministrazione', abbrev: 'LOGA', url: 'https://www.fedlex.admin.ch/eli/cc/1997/2022_2022_2022/it' },
    en: { title: 'Government and Administration Organisation Act', abbrev: 'GAOA', url: 'https://www.fedlex.admin.ch/eli/cc/1997/2022_2022_2022/en' },
  },
  {
    sr: '172.217.1',
    de: { title: 'Organisationsverordnung für das Eidgenössische Departement für Umwelt, Verkehr, Energie und Kommunikation', abbrev: 'OV-UVEK', url: 'https://www.fedlex.admin.ch/eli/cc/2000/44/de' },
    fr: { title: 'Ordonnance sur l\'organisation du Département fédéral de l\'environnement, des transports, de l\'énergie et de la communication', abbrev: 'Org DETEC', url: 'https://www.fedlex.admin.ch/eli/cc/2000/44/fr' },
    it: { title: 'Ordinanza sull\'organizzazione del Dipartimento federale dell\'ambiente, dei trasporti, dell\'energia e delle comunicazioni', abbrev: 'Org-DATEC', url: 'https://www.fedlex.admin.ch/eli/cc/2000/44/it' },
  },
  {
    sr: '172.220.1',
    de: { title: 'Bundespersonalgesetz', abbrev: 'BPG', url: 'https://www.fedlex.admin.ch/eli/cc/2001/123/de' },
    fr: { title: 'Loi sur le personnel de la Confédération', abbrev: 'LPers', url: 'https://www.fedlex.admin.ch/eli/cc/2001/123/fr' },
    it: { title: 'Legge sul personale federale', abbrev: 'LPers', url: 'https://www.fedlex.admin.ch/eli/cc/2001/123/it' },
  },
  {
    sr: '510.620',
    de: { title: 'Geoinformationsverordnung', abbrev: 'GeoIV', url: 'https://www.fedlex.admin.ch/eli/cc/2008/389/de' },
    fr: { title: 'Ordonnance sur la géoinformation', abbrev: 'OGéo', url: 'https://www.fedlex.admin.ch/eli/cc/2008/389/fr' },
    it: { title: 'Ordinanza sulla geoinformazione', abbrev: 'OGI', url: 'https://www.fedlex.admin.ch/eli/cc/2008/389/it' },
  },
  {
    sr: '513.12',
    de: { title: 'Verordnung über den Stab Bundesrat Nationale Alarmzentrale', abbrev: 'VSBN', url: 'https://www.fedlex.admin.ch/eli/cc/2008/351/de' },
    fr: { title: 'Ordonnance relative à l\'état-major Centrale nationale d\'alarme du Conseil fédéral', abbrev: 'OEMCN', url: 'https://www.fedlex.admin.ch/eli/cc/2008/351/fr' },
    it: { title: 'Ordinanza sullo stato maggiore del Consiglio federale Centrale nazionale d\'allarme', abbrev: 'OSMCN', url: 'https://www.fedlex.admin.ch/eli/cc/2008/351/it' },
  },
  {
    sr: '520.1',
    de: { title: 'Bevölkerungs- und Zivilschutzgesetz', abbrev: 'BZG', url: 'https://www.fedlex.admin.ch/eli/cc/2020/887/de' },
    fr: { title: 'Loi fédérale sur la protection de la population et sur la protection civile', abbrev: 'LPPCi', url: 'https://www.fedlex.admin.ch/eli/cc/2020/887/fr' },
    it: { title: 'Legge federale sulla protezione della popolazione e sulla protezione civile', abbrev: 'LPPC', url: 'https://www.fedlex.admin.ch/eli/cc/2020/887/it' },
  },
  {
    sr: '520.11',
    de: { title: 'Zivilschutzverordnung', abbrev: 'ZSV', url: 'https://www.fedlex.admin.ch/eli/cc/2020/888/de' },
    fr: { title: 'Ordonnance sur la protection civile', abbrev: 'OPCi', url: 'https://www.fedlex.admin.ch/eli/cc/2020/888/fr' },
    it: { title: 'Ordinanza sulla protezione civile', abbrev: 'OPCi', url: 'https://www.fedlex.admin.ch/eli/cc/2020/888/it' },
  },
  {
    sr: '520.12',
    de: { title: 'Bevölkerungsschutzverordnung', abbrev: 'BevSV', url: 'https://www.fedlex.admin.ch/eli/cc/2020/889/de' },
    fr: { title: 'Ordonnance sur la protection de la population', abbrev: 'OProP', url: 'https://www.fedlex.admin.ch/eli/cc/2020/889/fr' },
    it: { title: 'Ordinanza sulla protezione della popolazione', abbrev: 'OPPop', url: 'https://www.fedlex.admin.ch/eli/cc/2020/889/it' },
  },
  {
    sr: '730.05',
    de: { title: 'Verordnung über Gebühren und Aufsichtsabgaben im Energiebereich', abbrev: 'GebV-En', url: 'https://www.fedlex.admin.ch/eli/cc/2006/762/de' },
    fr: { title: 'Ordonnance sur les émoluments et les taxes de surveillance dans le domaine de l\'énergie', abbrev: 'Oémol-En', url: 'https://www.fedlex.admin.ch/eli/cc/2006/762/fr' },
    it: { title: 'Ordinanza sugli emolumenti e sulle tasse di vigilanza nel settore dell\'energia', abbrev: 'OE-En', url: 'https://www.fedlex.admin.ch/eli/cc/2006/762/it' },
  },
  {
    sr: '814.20',
    de: { title: 'Gewässerschutzgesetz', abbrev: 'GSchG', url: 'https://www.fedlex.admin.ch/eli/cc/1992/1860_1860_1860/de' },
    fr: { title: 'Loi fédérale sur la protection des eaux', abbrev: 'LEaux', url: 'https://www.fedlex.admin.ch/eli/cc/1992/1860_1860_1860/fr' },
    it: { title: 'Legge federale sulla protezione delle acque', abbrev: 'LPAc', url: 'https://www.fedlex.admin.ch/eli/cc/1992/1860_1860_1860/it' },
    en: { title: 'Federal Act on the Protection of Waters', abbrev: 'WPA', url: 'https://www.fedlex.admin.ch/eli/cc/1992/1860_1860_1860/en' },
  },
  {
    sr: '814.201',
    de: { title: 'Gewässerschutzverordnung', abbrev: 'GSchV', url: 'https://www.fedlex.admin.ch/eli/cc/1998/2863_2863_2863/de' },
    fr: { title: 'Ordonnance sur la protection des eaux', abbrev: 'OEaux', url: 'https://www.fedlex.admin.ch/eli/cc/1998/2863_2863_2863/fr' },
    it: { title: 'Ordinanza sulla protezione delle acque', abbrev: 'OPAc', url: 'https://www.fedlex.admin.ch/eli/cc/1998/2863_2863_2863/it' },
    en: { title: 'Waters Protection Ordinance', abbrev: 'WPO', url: 'https://www.fedlex.admin.ch/eli/cc/1998/2863_2863_2863/en' },
  },
  {
    sr: '921.0',
    de: { title: 'Waldgesetz', abbrev: 'WaG', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2521_2521_2521/de' },
    fr: { title: 'Loi fédérale sur les forêts', abbrev: 'LFo', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2521_2521_2521/fr' },
    it: { title: 'Legge federale sulle foreste', abbrev: 'LFo', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2521_2521_2521/it' },
    en: { title: 'Federal Act on Forest', abbrev: 'ForA', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2521_2521_2521/en' },
  },
  {
    sr: '921.01',
    de: { title: 'Waldverordnung', abbrev: 'WaV', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2538_2538_2538/de' },
    fr: { title: 'Ordonnance sur les forêts', abbrev: 'OFo', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2538_2538_2538/fr' },
    it: { title: 'Ordinanza sulle foreste', abbrev: 'OFo', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2538_2538_2538/it' },
    en: { title: 'Ordinance on Forest', abbrev: 'ForO', url: 'https://www.fedlex.admin.ch/eli/cc/1992/2538_2538_2538/en' },
  },
]

export const FEDLEX_LAW_COUNT = FEDLEX_LAWS.length

/** Localized entry for a law, falling back to German when the language is not available. */
export function lawText(law: FedlexLaw, lang: string): FedlexLawText {
  return law[lang as LawLang] ?? law.de
}
