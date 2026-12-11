from __future__ import annotations

import copy
import unittest

from decision_math import InputError, calculate


def valid_payload() -> dict:
    return {
        "current_price": 100,
        "scenarios": [
            {"name": "bear", "target_price": 75, "cash_distribution": 2, "probability": 0.15},
            {"name": "base", "target_price": 130, "cash_distribution": 2, "probability": 0.55},
            {"name": "bull", "target_price": 175, "cash_distribution": 2, "probability": 0.30},
        ],
        "minimum_required_return": 0.10,
        "benchmark_expected_return": 0.08,
        "active_return_premium": 0.03,
        "independent_stress_total_return": -0.30,
        "evidence": {
            "source_quality": 30,
            "freshness_sync": 20,
            "critical_coverage": 25,
            "cross_validation": 15,
            "assumption_transparency": 10,
        },
        "data_gate_passed": True,
        "positive_rating_veto": False,
        "unmodelable_veto": False,
    }


class DecisionMathTests(unittest.TestCase):
    def test_hurdle_entry_price_reproduces_required_return(self) -> None:
        payload = valid_payload()
        # Cumulative two-year hurdle, with different distributions in each scenario.
        payload.update(
            minimum_required_return=0.21,
            benchmark_expected_return=0.1664,
            active_return_premium=0.0657,
        )
        for scenario, cash in zip(payload["scenarios"], [0, 2, 4]):
            scenario["cash_distribution"] = cash
        result = calculate(payload)
        expected_price = (0.15 * 75 + 0.55 * 132 + 0.30 * 179) / 1.2321
        self.assertAlmostEqual(result["hurdle_entry_price"], expected_price)
        payload["current_price"] = expected_price
        at_hurdle = calculate(payload)
        self.assertAlmostEqual(at_hurdle["expected_total_return"], result["hurdle_return"])
        self.assertAlmostEqual(at_hurdle["hurdle_entry_price"], expected_price)

    def test_entry_price_uses_fallback_hurdle_and_keeps_veto(self) -> None:
        payload = valid_payload()
        payload.update(benchmark_expected_return=None, unmodelable_veto=True)
        result = calculate(payload)
        self.assertAlmostEqual(result["hurdle_entry_price"], 137.25 / 1.10)
        self.assertEqual(result["final_rating"], "暂不评级")

    def test_no_positive_finite_entry_cap_at_minus_one_hurdle(self) -> None:
        payload = valid_payload()
        payload.update(minimum_required_return=-1, benchmark_expected_return=None)
        self.assertIsNone(calculate(payload)["hurdle_entry_price"])

    def test_no_positive_entry_price_when_every_scenario_is_a_total_loss(self) -> None:
        payload = valid_payload()
        for scenario in payload["scenarios"]:
            scenario.update(target_price=0, cash_distribution=0)
        result = calculate(payload)
        self.assertEqual(result["expected_total_return"], -1)
        self.assertIsNone(result["hurdle_entry_price"])

    def test_large_terminal_proceeds_can_have_a_finite_entry_price(self) -> None:
        payload = valid_payload()
        payload.update(current_price=1e308, minimum_required_return=1)
        for scenario in payload["scenarios"]:
            scenario.update(target_price=1e308, cash_distribution=1e308)
        self.assertEqual(calculate(payload)["hurdle_entry_price"], 1e308)
        payload["minimum_required_return"] = 0.1
        self.assertIsNone(calculate(payload)["hurdle_entry_price"])

    def test_entry_price_is_invariant_to_order_of_offsetting_distributions(self) -> None:
        payload = valid_payload()
        terms = [(-1e30, 0.25), (1, 0.5), (1e30, 0.25)]
        for scenario, (cash, weight) in zip(payload["scenarios"], terms):
            scenario.update(target_price=0, cash_distribution=cash, probability=weight)
        expected = 0.5 / 1.11
        self.assertAlmostEqual(calculate(payload)["hurdle_entry_price"], expected)
        payload["scenarios"].reverse()
        self.assertAlmostEqual(calculate(payload)["hurdle_entry_price"], expected)

    def test_entry_price_inverts_etr_for_weights_inside_sum_tolerance(self) -> None:
        payload = valid_payload()
        payload.update(minimum_required_return=-0.9999999999, benchmark_expected_return=None)
        payload["scenarios"][1]["probability"] += 9e-10
        result = calculate(payload)
        payload["current_price"] = result["hurdle_entry_price"]
        at_hurdle = calculate(payload)
        self.assertAlmostEqual(at_hurdle["expected_total_return"], result["hurdle_return"], places=14)

    def test_strong_buy_when_all_gates_pass(self) -> None:
        result = calculate(valid_payload())
        self.assertEqual(result["base_rating"], "强力买入")
        self.assertEqual(result["final_rating"], "强力买入")
        self.assertAlmostEqual(result["probability_sum"], 1.0)

    def test_positive_rating_is_capped_by_veto(self) -> None:
        payload = valid_payload()
        payload["positive_rating_veto"] = True
        result = calculate(payload)
        self.assertEqual(result["final_rating"], "持有/观察")
        self.assertIn("存在正面评级否决项", result["downgrade_reasons"])

    def test_data_gate_failure_returns_not_rated(self) -> None:
        payload = valid_payload()
        payload["data_gate_passed"] = False
        result = calculate(payload)
        self.assertEqual(result["final_rating"], "暂不评级")

    def test_omitted_veto_flags_preserve_metrics_and_withhold_rating(self) -> None:
        flags = ("positive_rating_veto", "unmodelable_veto")
        expected = calculate(valid_payload())
        for missing in ((flags[0],), (flags[1],), flags):
            with self.subTest(missing=missing):
                payload = valid_payload()
                for field in missing:
                    del payload[field]
                result = calculate(payload)
                self.assertEqual(result["expected_total_return"], expected["expected_total_return"])
                self.assertEqual(result["base_rating"], expected["base_rating"])
                self.assertEqual(result["final_rating"], "暂不评级")
                for field in missing:
                    self.assertIn(f"未核实否决项：{field}", result["downgrade_reasons"])

    def test_explicit_invalid_veto_flags_are_errors(self) -> None:
        for field in ("positive_rating_veto", "unmodelable_veto"):
            for invalid in (None, 0, "false"):
                with self.subTest(field=field, invalid=invalid):
                    payload = valid_payload()
                    payload[field] = invalid
                    with self.assertRaisesRegex(InputError, field):
                        calculate(payload)

    def test_scenario_labels_must_follow_total_returns_including_cash(self) -> None:
        for index in (0, 1):
            with self.subTest(index=index):
                payload = valid_payload()
                payload["scenarios"][index]["cash_distribution"] = 100
                with self.assertRaisesRegex(InputError, "bear <= base <= bull"):
                    calculate(payload)

    def test_scenario_order_accepts_roundoff_and_arbitrary_json_row_order(self) -> None:
        payload = valid_payload()
        bear, base, _ = payload["scenarios"]
        bear["cash_distribution"] = 60 + 1e-12
        base["target_price"] = 133
        payload["scenarios"].reverse()
        result = calculate(payload)
        self.assertAlmostEqual(result["scenarios"]["base"]["total_return"], 0.35)

    def test_weak_evidence_caps_sell_language(self) -> None:
        payload = valid_payload()
        payload["scenarios"] = [
            {"name": "bear", "target_price": 40, "cash_distribution": 0, "probability": 0.30},
            {"name": "base", "target_price": 70, "cash_distribution": 0, "probability": 0.50},
            {"name": "bull", "target_price": 90, "cash_distribution": 0, "probability": 0.20},
        ]
        payload["evidence"] = {
            "source_quality": 20,
            "freshness_sync": 14,
            "critical_coverage": 18,
            "cross_validation": 5,
            "assumption_transparency": 7,
        }
        result = calculate(payload)
        self.assertEqual(result["base_rating"], "卖出/回避")
        self.assertEqual(result["final_rating"], "减持/回避新增仓位")

    def test_etr_exactly_at_strong_buy_boundary_is_strong_buy(self) -> None:
        # ETR = 0.21 and H = 0.01 + 0.10 = 0.11, so ETR == H + 10pct; float addition must not flip it.
        payload = valid_payload()
        payload["benchmark_expected_return"] = 0.01
        payload["active_return_premium"] = 0.10
        payload["scenarios"] = [
            {"name": "bear", "target_price": 121.0, "cash_distribution": 0, "probability": 0.1},
            {"name": "base", "target_price": 121.0, "cash_distribution": 0, "probability": 0.2},
            {"name": "bull", "target_price": 121.0, "cash_distribution": 0, "probability": 0.7},
        ]
        payload["independent_stress_total_return"] = -0.10
        result = calculate(payload)
        self.assertAlmostEqual(result["hurdle_return"], 0.11)
        self.assertAlmostEqual(result["expected_total_return"], 0.21)
        self.assertEqual(result["base_rating"], "强力买入")

    def test_strong_buy_downgraded_to_buy_when_stress_loss_misses_strong_gate(self) -> None:
        # SL = -40%: fails the strong-buy gate (> -35%) but passes the buy gate (> -50%).
        payload = valid_payload()
        payload["scenarios"] = [
            {"name": "bear", "target_price": 60, "cash_distribution": 0, "probability": 0.30},
            {"name": "base", "target_price": 150, "cash_distribution": 0, "probability": 0.50},
            {"name": "bull", "target_price": 170, "cash_distribution": 0, "probability": 0.20},
        ]
        result = calculate(payload)
        self.assertEqual(result["base_rating"], "强力买入")
        self.assertAlmostEqual(result["stress_loss"], -0.40)
        self.assertEqual(result["final_rating"], "买入")
        self.assertIn("未同时满足强力买入的 PCR/SL/ECS 门槛", result["downgrade_reasons"])

    def test_benchmark_missing_falls_back_to_minimum_return(self) -> None:
        payload = valid_payload()
        del payload["benchmark_expected_return"]
        payload["minimum_required_return"] = 0.12
        result = calculate(payload)
        self.assertTrue(result["benchmark_fallback_used"])
        self.assertAlmostEqual(result["hurdle_return"], 0.12)

    def test_probability_sum_must_equal_one(self) -> None:
        payload = copy.deepcopy(valid_payload())
        payload["scenarios"][0]["probability"] = 0.10
        with self.assertRaises(InputError):
            calculate(payload)

    def test_evidence_values_are_discrete(self) -> None:
        for invalid in (29, [], {}, True):
            with self.subTest(invalid=invalid):
                payload = valid_payload()
                payload["evidence"]["source_quality"] = invalid
                with self.assertRaisesRegex(InputError, "source_quality"):
                    calculate(payload)


if __name__ == "__main__":
    unittest.main()
