# OSF preregistration, English text ready to paste

Template: Secondary Data Preregistration (van den Akker et al., 2021). The answers follow the 25 questions of the template in their order, grouped by the pages of the OSF form. The question labels are given as in the template. If a label on the form reads slightly differently, match it by its number and order.

Before submitting, see the last section.

---

## Page 1. Study Information

### Q1. Working title

Monthly probabilistic forecast of soybean yield by department in the province of Córdoba, Argentina, using public data.

### Q2. Authors

Andrés Funes. Master's thesis, Master in Big Data and Business Analytics, ADEN.

### Q3. Research questions

Can a forecast built only from public climate, vegetation and El Niño-Southern Oscillation (ENSO) data, issued once a month from October to March, anticipate the soybean yield of each department of Córdoba, and the probability of a bad season, better than the department's yield trend and the historical frequency of bad seasons? From which month of the season does it do so, and how useful is it to decision makers?

### Q4. Hypotheses

Each hypothesis is stated together with the condition that would refute it. A well measured negative result is also a valid result. The rationale is that the relationship between ENSO and Pampas crop yields (Podestá et al., 1999) and studies linking drought indices to yield (Rubio et al., 2021) indicate that part of the yield risk is predictable during the season.

The confirmatory tests use the main model, Ridge regression with a normal predictive distribution. H1, H2 and H4 are tested at the 1 February issue, which uses data up to 31 January, and this is the only confirmatory test of each. The other issue months are reported as a skill curve for H3 and are not used to confirm H1, H2 or H4.

- H1. With information up to each issue month, the forecast reduces the error relative to the department's yield trend. Refuted if the lower bound of the 95 % confidence interval of the skill score (mean squared error skill relative to the trend) at the February issue, obtained by resampling whole seasons, is less than or equal to zero.
- H2. The bad-season probabilities are calibrated and improve on the historical frequency. Refuted if, at the February issue, the lower bound of the 95 % confidence interval of the Brier skill score, obtained by resampling whole seasons, is less than or equal to zero, or if the reliability curve falls outside the consistency bands.
- H3. Forecast skill increases as the season progresses. In each bootstrap replicate, the skill score is computed for each issue month from October to March, a straight line is fitted to those six values and its slope is kept. Refuted if the lower bound of the 95 % interval of that slope is less than or equal to zero.
- H4. For some ratio between the cost of protection and the avoidable loss, using the forecast is better than not using it. Tested at the February issue for a cost-loss ratio of 0.15, which is the bad-season frequency under the 15th percentile threshold. Refuted if the lower bound of the 95 % interval of the relative economic value at that ratio is less than or equal to zero. The full curve, from 0 to 1, is reported descriptively.

The framework is frequentist, with intervals obtained by resampling seasons, and all four hypotheses are directional.

---

## Page 2. Data Description

### Q5. Name and description of dataset(s)

- Agricultural Estimates (Estimaciones agrícolas) of Argentina's Secretariat of Agriculture, Livestock and Fisheries (SAGyP). Sown and harvested area, production and yield by department, for all crops since 1969/70. The category used is total soybean in the province of Córdoba, seasons 2000/01 to 2024/25.
- CHIRPS version 3, gridded precipitation at 0.05 degrees.
- ERA5-Land, gridded temperature and soil moisture at 0.1 degrees.
- MOD13Q1 version 6.1, NDVI and EVI every 16 days at 250 m, and MOD11A2 version 6.1, land surface temperature every eight days at 1 km, for the TVDI.
- Relative Oceanic Niño Index (RONI) of the NOAA Climate Prediction Center, for the ENSO phase.
- National Crop Map of Argentina's National Agricultural Technology Institute (INTA), used as a soybean mask, from 2018/19.
- Department boundaries of Argentina's National Geographic Institute (IGN).

### Q6. Is the data openly available?

Yes. All sources are public and free. ERA5-Land and the MODIS products require a free registration. The SAGyP series is licensed under CC BY 4.0.

### Q7. Data access

- SAGyP, datos.gob.ar, dataset Estimaciones agrícolas, file estimaciones-agricolas-2026-03.csv.
- CHIRPS, download site of the Climate Hazards Center, University of California, Santa Barbara.
- ERA5-Land, Copernicus Climate Data Store.
- MOD13Q1 and MOD11A2, NASA Earthdata.
- RONI, NOAA Climate Prediction Center table.
- INTA National Crop Map, Zenodo, doi 10.5281/zenodo.8286326.

### Q8. Date of download

- SAGyP, March 2026 release. First read and downloaded on 8 December 2026.
- NASA POWER, 2001 to 2025 rainfall climatology, accessed on 11 December 2026 to describe the study area. It is not part of the forecast.
- CHIRPS, ERA5-Land, MODIS, RONI and the INTA National Crop Map have not been downloaded yet.

### Q9. Data collection

SAGyP compiles its estimates with its provincial offices, from surveys and local informants, and consolidates them at the end of each season. Yield is computed over harvested area, so it does not reflect plots that were lost and not harvested. CHIRPS combines satellite estimates with ground stations. ERA5-Land is a reanalysis, a land surface model driven by the ERA5 atmosphere. MODIS comes from the Terra satellite, which stopped observing on 1 December 2026, although its historical archive remains available.

Gridded variables are summarised by department by averaging the soybean pixels of the INTA mask. A single mask is used for the whole series, the union of the soybean pixels of all INTA maps available since 2018/19. For earlier seasons this assumes that soybean occupied the same fields, which is a limitation of the study.

### Q10. Codebooks

Each source is documented on its website. From SAGyP the columns used are cultivo, anio (first year of the season, 2022 is season 2022/23), campania, provincia_id, departamento and rendimiento_kgxha, plus the area columns. From the other sources, the variables described under Measured variables are used.

---

## Page 3. Variables

### Q11. Manipulated variables

None. This is an observational study of secondary data.

### Q12. Measured variables

- Outcome. Total soybean yield over harvested area, in kg/ha, by department and season, expressed as the relative anomaly with respect to the trend, A = (R − T) / T, where R is observed yield and T is trend yield.
- Trend. Linear in all departments, fitted at each step of the expanding window using only the seasons before the one being forecast. A quadratic trend is reported as a sensitivity analysis. This is the same trend used in the baseline already computed (see Prior knowledge).
- Bad season. Relative anomaly below the 15th percentile of the relative anomalies of the previous seasons of the same department, computed as residuals of the trend fitted on those seasons. This is the main threshold. The fixed threshold to be agreed with insurers and banks that the thesis plan originally envisaged is dropped, because that agreement cannot be obtained before this registration. The 10th and 20th percentiles are reported as sensitivity analyses.

Confirmatory predictors. Five, all by department, averaging only soybean pixels, expressed as anomalies with respect to the climatology of the previous seasons, and computed with data up to the last day of the month before each issue. Accumulations start on 1 October, with no extra weight for any month.

1. Rainfall accumulated since 1 October, from CHIRPS, as a percentage anomaly.
2. Soil moisture from 0 to 100 cm, mean of the last month, from ERA5-Land, as a standardised anomaly.
3. Number of days with maximum temperature above 35 °C accumulated since 1 December, from ERA5-Land. It is zero for the October to December issues.
4. Mean NDVI of the last month, from MOD13Q1, as a standardised anomaly, from the December issue on.
5. RONI of the latest published three-month running season, from the Climate Prediction Center.

Rainfall of the last month, maximum EVI since 1 December and mean TVDI of the last month are computed only for exploratory analyses and are not used to test the hypotheses. The list is kept short because, with 15 evaluated seasons and high correlation between departments, more predictors would increase the risk of overfitting and several would be redundant. The final CHIRPS data for a month are released around the middle of the following month, so in real time the last stretch of rainfall would come from the preliminary version. The retrospective evaluation uses the final version, and this is declared as a limitation.

### Q13. Unit of analysis and sample size

The unit is the department-season pair. The 19 departments of Córdoba with a complete yield series from 2000/01 to 2024/25 are included. They account for 99.5 % of the area sown with soybean. The six departments with incomplete series, Pocho, San Alberto, San Javier, Sobremonte, Cruz del Eje and Minas, are excluded from the evaluation and described separately.

The evaluation uses an expanding window. The first evaluated season is 2010/11, with ten previous seasons, and each following season adds the previous one to the training set, up to 2024/25. This gives 285 evaluated pairs per issue month, from October to March. The sample size is set by data availability, since MODIS starts in February 2000 and the last consolidated SAGyP season is 2024/25. If SAGyP releases 2025/26 during the study, it will be reported separately as an additional evaluation outside this registration.

### Q14. Missing data

There is no missing yield data in the 19 departments. If a predictor is missing for a department and month, for example because of clouds in MODIS, the last available observation within the same month is used. If there is none, the case is reported.

### Q15. Outliers

No season is excluded as an outlier. Extreme seasons, such as 2022/23, are precisely the events the forecast is meant to anticipate. The sample size does not change.

### Q16. Sampling weights

There are no sampling weights, since all departments with a complete series are used. In the metrics every department-season pair has the same weight. Metrics weighted by each department's sown area are reported as a sensitivity analysis.

---

## Page 4. Knowledge of Data

### Q17. Prior publication/dissemination

There are no previous publications or presentations using these data. The only prior work is the thesis plan itself, submitted to the supervisor in December 2026, which includes the exploration of its section V.2 and the baseline of its section V.3.

### Q18. Prior knowledge

The following was done before this registration.

- The SAGyP yield series was explored (section V.2 of the thesis plan). Using a linear trend fitted to the whole series, for descriptive purposes only, the trend, the standard deviation of the anomaly and the worst season of each department were computed, together with the correlation between departments' anomalies, 0.63 on average, and the ratio between harvested and sown area. It is therefore known that 2022/23 was the worst season of the series and that bad seasons tend to hit the whole province at once.
- The baseline of section V.3 was computed, with a linear trend, an expanding window and the historical frequency of bad seasons under the 15th percentile, over the 285 pairs from 2010/11 to 2024/25. The code is in the repository github.com/anfunes649-cpu/tfm-pronostico-rendimiento, commit 44d0b98. Results, root mean squared error 757 kg/ha, mean absolute error 579 kg/ha and 43 bad seasons, 15.1 %, 38 of them in 2011/12, 2017/18, 2021/22 and 2022/23.
- To describe the study area, mean yield and its variability were compared across departments with mean October to March rainfall from NASA POWER, 2001 to 2025. This was a cross-sectional comparison of averages for 19 departments, in which more rainfall was associated with higher mean yield and lower variability. It does not use the year-to-year relationship between climate and yield that the forecast exploits, and NASA POWER is not one of the forecast's sources.
- As general knowledge of the agricultural sector, it is known that the 2022/23 season was a drought associated with La Niña. This knowledge does not come from any analysis by the author relating climate and yield.
- CHIRPS, ERA5-Land, MODIS and RONI have not been downloaded yet, and no model relating predictors to yield season by season has been fitted.

What is already known about yield could influence decisions such as the bad-season threshold or the trend shape, and knowing which seasons were bad could influence the choice of predictors. To limit that bias, these decisions are fixed in this registration before the climate and vegetation data are accessed, and their alternatives are reported as sensitivity analyses.

---

## Page 5. Analyses

### Q19. Statistical models

- Main model. Ridge regression estimating the expected relative anomaly by department and issue month. The predictive distribution is normal, centred on that estimate, with a spread equal to the standard deviation of the model errors in the internal time-based validation of each window. The bad-season probability is derived from it.
- Comparison models. Ridge with quadratic terms, LightGBM, quantile regression, conformal prediction and LightGBM with a quantile objective.
- Reference forecasts. Department trend, historical bad-season frequency, ENSO-conditioned climatology, the TVDI approach of Rubio et al. (2021) evaluated out of sample, and SAGyP's monthly provincial estimates.
- Every model is refitted at each step of the expanding window using only the seasons before the evaluated one. Anomaly forecasts are converted back to kg/ha by multiplying by the trend.
- A single model is fitted for the 19 departments, without department as a predictor, because the relative anomaly already puts them on the same scale.
- Ridge's penalty is chosen in each window by an internal time-based validation that uses only the seasons of that window, among 13 values from 0.001 to 1,000 on a logarithmic scale. LightGBM uses a fixed configuration with no tuning, with 100 trees, maximum depth of three, learning rate of 0.05 and at least 20 cases per leaf.
- Metrics by hypothesis. H1, mean squared error skill score relative to the trend, together with root mean squared error and mean absolute error in kg/ha. H2, Brier score, Brier skill score relative to the historical frequency, reliability curve and Murphy decomposition. H3, skill score by issue month and the slope of that curve. H4, relative economic value of the cost-loss model at a ratio of 0.15 as the main test, and for ratios from 0 to 1 as a descriptive curve. In addition, the continuous ranked probability score (CRPS) in kg/ha for the full distribution.

### Q20. Effect size

No effect size is predicted and no smallest effect size of interest is set. It is enough that the lower bound of the 95 % interval lies above zero.

### Q21. Statistical power

No power analysis is performed, because the sample is fixed by the available data. Precision is limited by the number of seasons, not by the number of pairs. With an average correlation of 0.63 between departments, the 19 departments of a season carry about as much information as one or two independent ones, so the effective sample size is close to the 15 evaluated seasons. Wide intervals are therefore expected, especially for H2, where the 43 cases are concentrated in four seasons.

### Q22. Inference criteria

95 % intervals from a bootstrap that resamples whole seasons with replacement, each with its 19 departments, between the 2.5th and 97.5th percentiles, with 2,000 replicates and seed 2026. The hypotheses are directional and are assessed with the lower bound of the interval. No correction for multiple comparisons is applied, because a single main test is fixed in advance for each hypothesis and everything else is reported descriptively. The consistency bands of the reliability curve are computed by resampling (Bröcker and Smith, 2007), with five probability bins, 0 to 0.1, 0.1 to 0.2, 0.2 to 0.3, 0.3 to 0.5 and 0.5 to 1.

### Q23. Data analysis issues / assumption violations

If the error distribution is skewed, the normal distribution is compared with the quantile and conformal alternatives, but the main test stays with the registered model. Isotonic recalibration, learned only from past seasons, is not part of the main tests and is reported as a sensitivity analysis. If a model fails to converge in a window, this is reported and the trend is used as the forecast for that step.

### Q24. Reliability and robustness testing

The main analysis is repeated with the 10th and 20th percentile thresholds, with yield over sown area, with the first-crop soybean series, with a quadratic trend and with metrics weighted by sown area. If the conclusions hold, the result is considered robust to those choices.

### Q25. Exploratory analysis

The following will be presented as exploratory. Models adding last-month rainfall, maximum EVI and TVDI to the five confirmatory predictors, the comparison between alternative models, results by department, issue months other than the main one, the evaluation of season 2025/26 if released, and any analysis not listed in this registration. If a deviation from this plan becomes necessary, it will be reported with its justification and results will be shown with and without the change.

---

## Before submitting

PENDING. Confirm that Q18 lists everything you have already looked at in the data. If at any point you looked at rainfall, NDVI or any other variable for a specific season together with its yield, add it. It is better to declare too much than too little. Also check the dates in Q8 against your files, and make a final commit with this text and add its identifier to Q18.
