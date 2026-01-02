#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(lme4)
})

data_dir    <- path.expand("~/Desktop/confounders")
setwd(data_dir)

# Modeling toggles
USE_MIXED_FIRST <- TRUE    
INCLUDE_AGE     <- TRUE  
USE_SIB_GAP     <- TRUE     
RELEVEL_SIB_GAP <- FALSE   

# Speed/safety
TIME_LIMIT_SECS <- 180       
MAXFUN_BOBYQA   <- 1e5      

make_sib_gap <- function(dis) {
  g <- as.character(dis$gap)
  g[g == "<4"] <- "1-3"
  in_1_10 <- g %in% c("1-3","4-6","7-10")
  dis$sib_gap <- factor(ifelse(in_1_10, "1-10", ">10"), levels=c("1-10",">10"))
  if (RELEVEL_SIB_GAP) dis$sib_gap <- relevel(dis$sib_gap, ref=">10")
  dis
}

make_parental_psych <- function(dis) {
  # Build a single 4-level factor from the three columns
  need <- c("father_has_Psychiatric","mother_has_Psychiatric","both_have_Psychiatric")
  miss <- setdiff(need, names(dis))
  if (length(miss)) stop("Missing parental psych columns: ", paste(miss, collapse=", "))
  f <- as.integer(dis$father_has_Psychiatric) == 1
  m <- as.integer(dis$mother_has_Psychiatric) == 1
  dis$parental_psych <- ifelse(!f & !m, "none",
                               ifelse(f & !m, "father",
                                      ifelse(!f & m, "mother", "both")))
  dis$parental_psych <- factor(dis$parental_psych, levels=c("none","father","mother","both"))
  dis
}

make_frequency_band <- function(dis) {
  need <- c("frequency_low","frequency_medium","frequency_high")
  if (!all(need %in% names(dis))) return(dis)
  L <- as.integer(dis$frequency_low)    == 1
  M <- as.integer(dis$frequency_medium) == 1
  H <- as.integer(dis$frequency_high)   == 1
  lab <- ifelse(L, "low", ifelse(M, "medium", ifelse(H, "high", NA)))
  dis$frequency_band <- factor(lab, levels=c("low","medium","high"))
  dis
}

ensure_factor <- function(x, levels=NULL) {
  if (is.null(levels)) return(factor(x))
  factor(x, levels=levels)
}

drop_zero_variance <- function(df, candidates) {
  keep <- c()
  for (nm in candidates) {
    if (!nm %in% names(df)) next
    v <- df[[nm]]
    if (is.factor(v)) v <- droplevels(v)
    if (length(unique(v)) > 1) keep <- c(keep, nm)
  }
  keep
}

fit_glmer_fast <- function(dis, formula_txt) {
  setTimeLimit(elapsed=TIME_LIMIT_SECS, transient=TRUE)
  on.exit(setTimeLimit(cpu=Inf, elapsed=Inf, transient=TRUE), add=TRUE)
  glmer(
    formula_txt, data=dis, weights=dis$count,
    family=binomial(link="logit"),
    nAGQ=0,  # Laplace
    control=glmerControl(optimizer="bobyqa",
                         optCtrl=list(maxfun=MAXFUN_BOBYQA),
                         calc.derivs=FALSE,
                         check.conv.grad = .makeCC("warning", tol=1e-3, relTol=NULL))
  )
}

fit_glm <- function(dis, formula_txt) {
  glm(formula_txt, data=dis, weights=dis$count, family=binomial(link="logit"))
}


base_terms_coefnames <- function(use_sib_gap, include_age) {
  # terms that depend on gap coding & age
  if (use_sib_gap && include_age) {
    core <- c("(Intercept)","sex2","sib_number2","sib_gap1-10","sib_number2:sib_gap>10",
              "age14-18","age>18",
              "paternal_age26-36","paternal_age>36","maternal_age26-36","maternal_age>36")
  } else if (use_sib_gap && !include_age) {
    core <- c("(Intercept)","sex2","sib_number2","sib_gap1-10","sib_number2:sib_gap1-10",
              "paternal_age26-36","paternal_age>36","maternal_age26-36","maternal_age>36")
  } else if (!use_sib_gap && include_age) {
    core <- c("(Intercept)","sex2","sib_number2","gap1-3","gap4-6","gap7-10","gap>10",
              "age14-18","age>18",
              "paternal_age26-36","paternal_age>36","maternal_age26-36","maternal_age>36")
  } else {
    core <- c("(Intercept)","sex2","sib_number2","gap1-3","gap4-6","gap7-10","gap>10",
              "paternal_age26-36","paternal_age>36","maternal_age26-36","maternal_age>36")
  }
  core
}

svars <- c(
  base_terms_coefnames(USE_SIB_GAP, INCLUDE_AGE),
  "urbanization_group2","urbanization_group3",           # baseline = 1
  "directionS","directionE","directionW",                # baseline = N
  "parental_psychfather","parental_psychmother","parental_psychboth",  # baseline = none
  "frequency_bandmedium","frequency_bandhigh",           # baseline = low
  "years_visible"                                        # numeric covariate
)

write_header <- function(outfile, svars) {
  s <- "Disease"
  for (nm in svars) {
    s1 <- if (nm == "sib_gap>10") "gap>10" else nm
    s  <- paste0(s, ",", s1, "_val,", s1, "_OR,", s1, "_ORL_CI95,", s1, "_ORU_CI95,", s1, "_pval")
  }
  s <- paste0(s, ",Model,Convergence,Note")
  write(s, file=outfile, append=FALSE)
}

append_row <- function(outfile, disease_name, res, svars, model_label="GLMER", conv_code=NA, note="") {
  s <- disease_name
  coefs <- summary(res)$coefficients
  for (nm in svars) {
    if (!nm %in% rownames(coefs)) {
      s <- paste(s, "NA,NA,NA,NA,NA", sep=",")
      next
    }
    val <- coefs[nm, 1]; std <- coefs[nm, 2]; z <- coefs[nm, 3]
    eff   <- exp(val)
    eff_L <- exp(val - 2*std)
    eff_H <- exp(val + 2*std)
    pval <- ifelse(z < 0, pnorm(z, lower.tail=TRUE), pnorm(z, lower.tail=FALSE))
    s <- paste(s, val, eff, eff_L, eff_H, pval, sep=",")
  }
  s <- paste(s, model_label, conv_code, note, sep=",")
  write(s, file=outfile, append=TRUE)
}

files <- list.files(pattern="*_sibv7_freq_discrete\\.csv$", full.names=FALSE)
files <- files[!grepl("\\.csv\\.bak$", files, ignore.case=TRUE)]
if (length(files) == 0) stop("No *_sibv7_freq_discrete.csv files found in ~/Desktop/confounders")

out <- file.path(getwd(), "Balanced_sibs.csv")
write_header(out, svars)

for (f in files) {
  message("Processing: ", f)
  dis <- read.csv(f, check.names=FALSE)
  
  disease_name <- names(dis)[1]
  
  # Factors 
  dis$sex               <- factor(dis$sex)
  dis$sib_number        <- factor(dis$sib_number)
  dis$gap               <- factor(dis$gap)
  dis$group             <- factor(dis$group)
  dis$paternal_age      <- factor(dis$paternal_age)
  dis$maternal_age      <- factor(dis$maternal_age)
  if (INCLUDE_AGE && "age" %in% names(dis)) dis$age <- factor(dis$age)
  
  dis$urbanization_group<- ensure_factor(dis$urbanization_group, levels=c(1,2,3))   # 1=rural baseline
  dis$direction         <- ensure_factor(dis$direction, levels=c("N","S","E","W"))  # N baseline
  
  if (USE_SIB_GAP) dis <- make_sib_gap(dis)
  dis <- make_parental_psych(dis)
  dis <- make_frequency_band(dis)
  
  # years_visible as numeric (centered)
  if ("years_visible" %in% names(dis)) {
    dis$years_visible <- as.numeric(dis$years_visible)
    dis$years_visible <- dis$years_visible - mean(dis$years_visible, na.rm=TRUE)
  }
  
  # Drop unused levels & detect zero-variance predictors
  dis <- droplevels(dis)
  
  # Build RHS with available, non-constant predictors
  base_terms <- c(
    "sex","sib_number",
    if (USE_SIB_GAP) "sib_gap" else "gap",
    if (USE_SIB_GAP) "sib_gap:sib_number" else "gap:sib_number",
    if (INCLUDE_AGE && "age" %in% names(dis)) "age",
    "paternal_age","maternal_age",
    "urbanization_group","direction",
    if ("parental_psych" %in% names(dis)) "parental_psych",
    if ("frequency_band" %in% names(dis)) "frequency_band",
    if ("years_visible" %in% names(dis)) "years_visible"
  )
  base_terms <- base_terms[!is.na(base_terms)]
  base_terms <- drop_zero_variance(dis, base_terms)
  if (length(base_terms) == 0) {
    fit <- glm(paste0(disease_name," ~ 1"), data=dis, weights=dis$count, family=binomial())
    append_row(out, disease_name, fit, svars, model_label="GLM", conv_code=NA, note="Only intercept (all predictors constant)")
    next
  }
  
  fe_rhs <- paste(base_terms, collapse=" + ")
  glmer_formula_txt <- paste0(disease_name, " ~ 1 + ", fe_rhs, " + (1|group)")
  glm_formula_txt   <- paste0(disease_name, " ~ 1 + ", fe_rhs)
  
  # Try fast GLMER, else GLM
  used_model <- "GLMER"; note <- ""; conv <- NA
  fit <- NULL
  if (USE_MIXED_FIRST) {
    fit <- try(fit_glmer_fast(dis, glmer_formula_txt), silent=TRUE)
    if (inherits(fit, "try-error")) {
      used_model <- "GLM"
      note <- "Fallback from GLMER"
      fit <- fit_glm(dis, glm_formula_txt)
    } else {
      conv <- tryCatch(fit@optinfo$conv$lme4$code, error=function(e) NA)
    }
  } else {
    used_model <- "GLM"
    fit <- fit_glm(dis, glm_formula_txt)
  }
  
  append_row(out, disease_name, fit, svars, model_label=used_model, conv_code=conv, note=note)
}

message("Done. Wrote: ", out)
