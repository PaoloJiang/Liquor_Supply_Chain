import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime
from app.utils.db import get_db
from app.services.baseline_service import BaselineService
from app.services.ml_service import MLService


class ModelEvaluationService:
    @staticmethod
    def evaluate_models(
        warehouse_id: str,
        product_code: str,
        horizon_days: int = 7,
        window: int = 7
    ) -> Dict[str, Any]:
        try:
            ml_result = MLService.forecast(
                warehouse_id=warehouse_id,
                product_code=product_code,
                horizon_days=horizon_days,
                model_type='rf'
            )

            baseline_result = BaselineService.forecast(
                warehouse_id=warehouse_id,
                product_code=product_code,
                horizon_days=horizon_days,
                window=window,
                method='ma'
            )

            if 'error' in ml_result and 'error' in baseline_result:
                return {
                    'error': 'Both ML and Baseline failed to generate predictions',
                    'warehouse_id': warehouse_id,
                    'product_code': product_code
                }

            actual_sales = ModelEvaluationService._get_actual_sales(
                warehouse_id, product_code, horizon_days
            )

            evaluation = {
                'warehouse_id': warehouse_id,
                'product_code': product_code,
                'evaluated_at': datetime.utcnow().isoformat(),
                'horizon_days': horizon_days,
                'window': window
            }

            if 'forecasts' in ml_result and not 'error' in ml_result:
                ml_predictions = [f['predicted_quantity'] for f in ml_result['forecasts']]
                evaluation['ml_model'] = {
                    'method': ml_result.get('method', 'random_forest'),
                    'predictions': ml_predictions
                }

                if actual_sales:
                    ml_actuals = actual_sales[:len(ml_predictions)]
                    evaluation['ml_model']['metrics'] = ModelEvaluationService._calculate_metrics(
                        ml_actuals, ml_predictions
                    )
            else:
                evaluation['ml_model'] = {'error': ml_result.get('error', 'Unknown error')}

            if 'forecasts' in baseline_result and not 'error' in baseline_result:
                baseline_predictions = [f['predicted_quantity'] for f in baseline_result['forecasts']]
                evaluation['baseline_model'] = {
                    'method': baseline_result.get('method', 'moving_average'),
                    'window': window,
                    'predictions': baseline_predictions
                }

                if actual_sales:
                    baseline_actuals = actual_sales[:len(baseline_predictions)]
                    evaluation['baseline_model']['metrics'] = ModelEvaluationService._calculate_metrics(
                        baseline_actuals, baseline_predictions
                    )
            else:
                evaluation['baseline_model'] = {'error': baseline_result.get('error', 'Unknown error')}

            if 'metrics' in evaluation.get('ml_model', {}) and 'metrics' in evaluation.get('baseline_model', {}):
                evaluation['comparison'] = ModelEvaluationService._calculate_comparison(
                    evaluation['ml_model']['metrics'],
                    evaluation['baseline_model']['metrics']
                )

            ModelEvaluationService._save_evaluation(evaluation)

            return evaluation

        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def _get_actual_sales(warehouse_id: str, product_code: str, days: int) -> List[float]:
        db = get_db()
        from datetime import timedelta
        start_date = datetime.utcnow() - timedelta(days=days)
        sales = list(db.sales_records.find({
            'warehouse_id': warehouse_id,
            'product_code': product_code,
            'created_at': {'$gte': start_date},
            'is_active': True
        }).sort('created_at', 1).limit(days))

        return [float(s.get('quantity', 0)) for s in sales]

    @staticmethod
    def _calculate_metrics(actual: List[float], predicted: List[float]) -> Dict[str, float]:
        mae = BaselineService.calculate_mae(actual, predicted)
        rmse = BaselineService.calculate_rmse(actual, predicted)
        mape = BaselineService.calculate_mape(actual, predicted)
        smape = BaselineService.calculate_smape(actual, predicted)

        return {
            'mae': round(mae, 4),
            'rmse': round(rmse, 4),
            'mape': round(mape, 2),
            'smape': round(smape, 2)
        }

    @staticmethod
    def _calculate_comparison(ml_metrics: Dict, baseline_metrics: Dict) -> Dict[str, Any]:
        comparison = {}

        for metric in ['mae', 'rmse', 'mape', 'smape']:
            ml_val = ml_metrics.get(metric, 0)
            baseline_val = baseline_metrics.get(metric, 0)

            if baseline_val != 0:
                improvement = ((baseline_val - ml_val) / baseline_val) * 100
            else:
                improvement = 0

            comparison[metric] = {
                'ml_value': ml_val,
                'baseline_value': baseline_val,
                'improvement_percent': round(improvement, 2),
                'winner': 'ml' if ml_val < baseline_val else 'baseline'
            }

        return comparison

    @staticmethod
    def _save_evaluation(evaluation: Dict[str, Any]) -> str:
        db = get_db()
        result = db.model_evaluations.insert_one(evaluation)
        return str(result.inserted_id)

    @staticmethod
    def get_evaluation_history(
        warehouse_id: str = None,
        product_code: str = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        db = get_db()
        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id
        if product_code:
            query['product_code'] = product_code

        evaluations = list(db.model_evaluations.find(query).sort('evaluated_at', -1).limit(limit))

        for eval_doc in evaluations:
            eval_doc['_id'] = str(eval_doc['_id'])
            if 'evaluated_at' in eval_doc and isinstance(eval_doc['evaluated_at'], datetime):
                eval_doc['evaluated_at'] = eval_doc['evaluated_at'].isoformat()

        return evaluations

    @staticmethod
    def get_evaluation_summary(warehouse_id: str = None) -> Dict[str, Any]:
        evaluations = ModelEvaluationService.get_evaluation_history(
            warehouse_id=warehouse_id,
            limit=100
        )

        if not evaluations:
            return {
                'total_evaluations': 0,
                'summary': {}
            }

        ml_wins = 0
        baseline_wins = 0
        total_comparisons = 0

        for eval_doc in evaluations:
            comparison = eval_doc.get('comparison', {})
            if comparison:
                total_comparisons += 1
                for metric_data in comparison.values():
                    if metric_data.get('winner') == 'ml':
                        ml_wins += 1
                    elif metric_data.get('winner') == 'baseline':
                        baseline_wins += 1

        return {
            'total_evaluations': len(evaluations),
            'total_metric_comparisons': total_comparisons,
            'ml_wins': ml_wins,
            'baseline_wins': baseline_wins,
            'ml_win_rate': round(ml_wins / max(total_comparisons * 4, 1) * 100, 2) if total_comparisons > 0 else 0,
            'recent_evaluations': evaluations[:10]
        }
