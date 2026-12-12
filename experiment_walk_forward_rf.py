"""Compare annual Random Forest tuning with the original forest.

Run with python -m scripts.experiment_walk_forward_rf.
Each year's grid selection uses only scores from earlier years.
"""
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import ParameterGrid

from scripts.tune_random_forest import CSV, FEATURE_SET, OUT
from src.spy_core import PRIOR_FOREST_CONFIG, expanding_year_splits, prepare_data, read_prices


PARAMETER_GRID = {
    'n_estimators': [100, 300],
    'max_depth': [3, 5, 7],
    'min_samples_leaf': [10, 20, 40],
}


def main():
    data, feature_groups = prepare_data(read_prices(CSV))
    columns = feature_groups[FEATURE_SET]
    splits = expanding_year_splits(data)
    baseline = {key: PRIOR_FOREST_CONFIG[key] for key in PARAMETER_GRID}
    candidates = [baseline] + [
        params for params in ParameterGrid(PARAMETER_GRID) if params != baseline
    ]
    years = list(splits)
    if len(years) < 2:
        raise ValueError('At least two annual folds are required.')

    history = []
    comparisons = []
    forecasts = []
    for year in years:
        if history:
            rankings = (
                pd.concat(history, ignore_index=True)
                .groupby('candidate_id')[['roc_auc', 'pr_auc']]
                .mean()
                .dropna(subset=['roc_auc'])
                .reset_index()
                .sort_values(['roc_auc', 'pr_auc', 'candidate_id'],
                             ascending=[False, False, True])
            )
            if rankings.empty:
                raise ValueError(f'No earlier fold supports ROC AUC selection for {year}.')
            selected = int(rankings.iloc[0].candidate_id)
        else:
            selected = None

        # The final year's results cannot inform any later selection in this run.
        candidate_ids = range(len(candidates)) if year != years[-1] else sorted({0, selected})
        models_to_export = [('Original RF', 0)]
        if selected is not None:
            models_to_export.append(('Walk-forward tuned RF', selected))

        train, valid = splits[year]
        actual = valid.downside_event
        has_both_classes = actual.nunique() == 2
        annual_records = []
        for candidate_id in candidate_ids:
            params = candidates[candidate_id]
            forest = RandomForestClassifier(
                **params, random_state=PRIOR_FOREST_CONFIG['random_state'], n_jobs=-1,
            )
            forest.fit(train[columns], train.downside_event)
            probability = forest.predict_proba(valid[columns])[:, list(forest.classes_).index(1)]
            annual_records.append({
                'phase': 'Annual validation', 'year': year,
                'n': len(valid), 'events': int(actual.sum()), 'event_rate': actual.mean(),
                'roc_auc': roc_auc_score(actual, probability) if has_both_classes else float('nan'),
                'pr_auc': average_precision_score(actual, probability) if has_both_classes else float('nan'),
                'brier': brier_score_loss(actual, probability),
                'candidate_id': candidate_id, **params,
            })
            for name, export_id in models_to_export:
                if candidate_id == export_id:
                    forecasts.append(pd.DataFrame({
                        'signal_date': valid.index,
                        'entry_date': valid.entry_date.to_numpy(),
                        'exit_date': valid.exit_date.to_numpy(),
                        'validation_year': year,
                        'model': name,
                        'candidate_id': candidate_id,
                        'event_probability': probability,
                    }))

        annual = pd.DataFrame(annual_records)
        if selected is not None:
            for name, candidate_id in models_to_export:
                comparisons.append(
                    annual.loc[annual.candidate_id == candidate_id]
                    .assign(model=name, selection_years=';'.join(str(y) for y in years if y < year))
                )
        history.append(annual)

    results = pd.concat(comparisons, ignore_index=True)
    output_dir = OUT / 'walk_forward_rf'
    output_dir.mkdir(parents=True, exist_ok=True)
    pd.concat(history, ignore_index=True).to_csv(output_dir / 'candidates.csv', index=False)
    results.to_csv(output_dir / 'comparison.csv', index=False)
    daily = pd.concat(forecasts, ignore_index=True).sort_values(['signal_date', 'model'])
    daily.to_csv(output_dir / 'daily_forecasts.csv', index=False)
    print(f'Saved {len(daily):,} dated forecasts to {output_dir / "daily_forecasts.csv"}')
    print(results[['year', 'model', 'events', 'roc_auc', 'pr_auc', 'brier']].to_string(index=False))
    print('\nMean annual metrics')
    print(results.groupby('model')[['roc_auc', 'pr_auc', 'brier']].mean().to_string())


if __name__ == '__main__':
    main()
