# Set Up

```bash
cd path to repo /margincalculator
conda create -n margincalculator python=3.11
conda activate margincalculator
pip install -e .
```

# Content

This project contains three folders: 
1. The initial margin calculator (1:57m to run the full validation)
2. Stressed margin model (about 15 minutes)
3. Portfolio optimisation (about 1.5 minutes)

Each folder has a `method.md` file describing its methodology, assumptions and limitations, plus a `results/` folder containing an analysis of its results.

# Sources

- Eurex Clearing (2014). *Eurex Clearing Prisma – Portfolio-based risk management* (brochure).
- Eurex Clearing (2015). *Eurex Clearing Prisma – User Guide Methodology Description*, November 2015, pp. 69–94 (public extract).
- Eurex Clearing circulars on the PFIO1 stress period VaR parameters: 091/17, 049/20, 094/21, 038/22, 013/23 and 014/24, and 019/23 (subsampling and robust VaR switched off from 3 July 2023). [Eurex Clearing circulars](https://www.eurex.com/ec-en/find/circulars/)
- International Monetary Fund (2016). *Germany: Financial Sector Assessment Program – Technical Note: Supervision, Oversight and Resolution Planning of Eurex Clearing AG*, Country Report 16/197, pp. 82 and 89. [Report](https://www.imf.org/external/pubs/ft/scr/2016/cr16197.pdf)
- J.P. Morgan/Reuters (1996). *RiskMetrics – Technical Document*, 4th edition. [Technical document](https://www.msci.com/documents/10199/5915b101-4206-4ba0-aee2-3449d5c7e95a)
- Eurex Clearing. *Cloud Prisma Margin Estimator (cPME)*. [cPME](https://cpme.eurex.com)
- Storn, R. and Price, K. (1997). “Differential Evolution – A Simple and Efficient Heuristic for Global Optimization over Continuous Spaces”, *Journal of Global Optimization* 11, 341–359.
- SciPy. `scipy.optimize.differential_evolution`. [Documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.differential_evolution.html)
