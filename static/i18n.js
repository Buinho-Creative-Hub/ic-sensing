// i18n.js — 4 línguas desde o início (requisito-mestre do IC: EN/PT/ES/SR)
// Dicionário simples client-side; preferência guardada em localStorage.

const IC_I18N = {
  en: {
    eyebrow: "Invisible Cartographies · Sensory map",
    intro: "Live sensory conditions in each room, measured by open-source sensors. Choose the spaces that feel right for you.",
    calm: "Calm", moderate: "Moderate", intense: "Intense", offline: "No data",
    noise_db: "Sound level", lux: "Light", co2_ppm: "Occupancy (CO₂)",
    temp_c: "Temperature", rh_pct: "Humidity",
    updated: "Updated", ago_min: "min ago", ago_now: "just now",
    back: "← All rooms", last24h: "Last 24 hours",
    eu: "Co-funded by the European Union. Views and opinions expressed are however those of the author(s) only and do not necessarily reflect those of the European Union or the European Education and Culture Executive Agency (EACEA). Neither the European Union nor EACEA can be held responsible for them.",
  },
  pt: {
    eyebrow: "Invisible Cartographies · Mapa sensorial",
    intro: "Condições sensoriais em tempo real em cada sala, medidas por sensores open-source. Escolhe os espaços certos para ti.",
    calm: "Calmo", moderate: "Moderado", intense: "Intenso", offline: "Sem dados",
    noise_db: "Nível sonoro", lux: "Luz", co2_ppm: "Ocupação (CO₂)",
    temp_c: "Temperatura", rh_pct: "Humidade",
    updated: "Atualizado", ago_min: "min atrás", ago_now: "agora mesmo",
    back: "← Todas as salas", last24h: "Últimas 24 horas",
    eu: "Cofinanciado pela União Europeia. Os pontos de vista e opiniões expressos são da exclusiva responsabilidade do(s) autor(es) e não refletem necessariamente os da União Europeia nem da EACEA. Nem a União Europeia nem a EACEA podem ser responsabilizadas por eles.",
  },
  es: {
    eyebrow: "Invisible Cartographies · Mapa sensorial",
    intro: "Condiciones sensoriales en tiempo real en cada sala, medidas por sensores open-source. Elige los espacios adecuados para ti.",
    calm: "Tranquilo", moderate: "Moderado", intense: "Intenso", offline: "Sin datos",
    noise_db: "Nivel sonoro", lux: "Luz", co2_ppm: "Ocupación (CO₂)",
    temp_c: "Temperatura", rh_pct: "Humedad",
    updated: "Actualizado", ago_min: "min atrás", ago_now: "ahora mismo",
    back: "← Todas las salas", last24h: "Últimas 24 horas",
    eu: "Cofinanciado por la Unión Europea. Las opiniones y puntos de vista expresados solo comprometen a su(s) autor(es) y no reflejan necesariamente los de la Unión Europea o los de la EACEA. Ni la Unión Europea ni la EACEA pueden ser considerados responsables de ellos.",
  },
  sr: {
    eyebrow: "Invisible Cartographies · Senzorna mapa",
    intro: "Senzorni uslovi u svakoj prostoriji uživo, mereni open-source senzorima. Izaberi prostore koji ti odgovaraju.",
    calm: "Mirno", moderate: "Umereno", intense: "Intenzivno", offline: "Nema podataka",
    noise_db: "Nivo zvuka", lux: "Svetlo", co2_ppm: "Popunjenost (CO₂)",
    temp_c: "Temperatura", rh_pct: "Vlažnost",
    updated: "Ažurirano", ago_min: "min ranije", ago_now: "upravo sada",
    back: "← Sve prostorije", last24h: "Poslednja 24 sata",
    eu: "Sufinansira Evropska unija. Izraženi stavovi i mišljenja pripadaju isključivo autoru(ima) i ne odražavaju nužno stavove Evropske unije ili EACEA. Ni Evropska unija ni EACEA ne mogu se smatrati odgovornima za njih.",
  },
};

function icLang() {
  return localStorage.getItem("ic-lang") || "en";
}

function icT(key) {
  const lang = icLang();
  return (IC_I18N[lang] && IC_I18N[lang][key]) || IC_I18N.en[key] || key;
}

function icSetLang(lang) {
  localStorage.setItem("ic-lang", lang);
  document.documentElement.lang = lang;
  document.querySelectorAll(".lang-switch button").forEach((b) => {
    b.setAttribute("aria-pressed", b.dataset.lang === lang ? "true" : "false");
  });
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = icT(el.dataset.i18n);
  });
  if (typeof icRefresh === "function") icRefresh(); // re-render dados com labels novas
}

function icInitLang() {
  document.querySelectorAll(".lang-switch button").forEach((b) => {
    b.addEventListener("click", () => icSetLang(b.dataset.lang));
  });
  icSetLang(icLang());
}
