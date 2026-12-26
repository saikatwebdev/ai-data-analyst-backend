import math

import pandas as pd


from app.analysis.profiler import profile_dataset
from app.analysis.statistics import numerical_statistics
from app.analysis.outliers import detect_outliers
from app.analysis.correlations import correlation_analysis
from app.analysis.categorical import categorical_analysis
from app.analysis.numerical import numerical_summary

def run_eda(df: pd.DataFrame)->dict:
   summary = dataset_summary(df)
   profile =  profile_dataset(df)
   statistics = numerical_statistics(df)
   outliers = detect_outliers(df)
   correlations = correlation_analysis(df)
   categoricals = categorical_analysis(df)
   numerical = numerical_summary(df)

   return _json_safe({
      "summary":summary,
      "profile": profile,
      "statistics": statistics,
      "numerical_summary":numerical,
      "outliers": outliers,
      "correlations": correlations,
      "categoricals": categoricals
   })


def _json_safe(value):
   """Replace NaN and infinity with None so the result can be sent as JSON.
   (For example, the std of a one-row column or the correlation of a
   constant column is NaN.)"""
   if isinstance(value, dict):
      return {key: _json_safe(item) for key, item in value.items()}
   if isinstance(value, (list, tuple)):
      return [_json_safe(item) for item in value]
   if isinstance(value, float) and not math.isfinite(value):
      return None
   return value


def dataset_summary(df:pd.DataFrame)->dict:
   return{
      "rows":len(df),
      "columns":len(df.columns),
      "memory_usage_mb": round(
         df.memory_usage(deep=True).sum() / (1024 ** 2),
         2
      ),
   }