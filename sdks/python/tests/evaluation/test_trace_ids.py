from unittest.mock import Mock, patch

from opentelemetry.trace import SpanContext

from langwatch.evaluation import _prepare_data


def test_evaluation_preserves_leading_zeros_in_request_and_span_input():
    span = Mock()
    span.get_span_context.return_value = SpanContext(
        trace_id=0x00AB123456789ABCDEF0123456789ABC,
        span_id=0x00CD123456789ABC,
        is_remote=False,
    )

    with patch("langwatch.evaluation.get_current_span", return_value=span):
        request = _prepare_data(
            slug="langevals/exact_match", name=None, data={}, span=span
        )

    body = request["json"]
    span_input = span.update.call_args.kwargs["input"]["value"]
    for attributes in (body, body["data"], span_input):
        assert attributes["trace_id"] == "00ab123456789abcdef0123456789abc"
        assert attributes["span_id"] == "00cd123456789abc"


def test_evaluation_pads_single_digit_ids_without_an_explicit_span():
    span = Mock()
    span.get_span_context.return_value = SpanContext(
        trace_id=0x1,
        span_id=0xA,
        is_remote=False,
    )

    with patch("langwatch.evaluation.get_current_span", return_value=span):
        request = _prepare_data(slug="langevals/exact_match", name=None, data={})

    body = request["json"]
    for attributes in (body, body["data"]):
        assert attributes["trace_id"] == "00000000000000000000000000000001"
        assert attributes["span_id"] == "000000000000000a"
