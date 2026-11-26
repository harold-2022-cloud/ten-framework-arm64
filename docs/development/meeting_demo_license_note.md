# Meeting Demo License Note

Last checked: 2026-10-14

## Summary

The planned speaker separation feature should be described as anonymous
speaker diarization. It labels different speakers within the same meeting as
"speaker 1", "speaker 2", and so on. It is not voiceprint enrollment, and it
does not identify a real person across meetings.

This distinction matters for both license and privacy review. Anonymous
speaker diarization has a lower compliance risk than biometric identity
recognition, provided that we do not store cross-meeting voice embeddings or
map speaker labels to real identities without a separate review.

## License Check

| Item | Model or package | Source | License | Commercial use | Demo or device redistribution |
| --- | --- | --- | --- | --- | --- |
| Speaker segmentation | `pyannote/segmentation-3.0` / `sherpa-onnx-pyannote-segmentation-3-0` | [pyannote on Hugging Face](https://huggingface.co/pyannote/segmentation-3.0/tree/main), used through the sherpa-onnx ONNX bundle | MIT | Generally allowed | Generally allowed if MIT license and notice are preserved. The original Hugging Face model is gated, so keep source and access records. |
| Speaker embedding | `3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx` | [3D-Speaker](https://github.com/modelscope/3D-Speaker/blob/main/README.md?plain=1) / ModelScope / sherpa-onnx release | Apache-2.0 | Generally allowed | Generally allowed if Apache-2.0 license and notice are preserved. Keep the exact model card and revision used. |
| Diarization runtime | `sherpa-onnx` | [k2-fsa/sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) | Apache-2.0 | Generally allowed | Generally allowed if Apache-2.0 license and notice are preserved. |
| VAD | `ten-vad.onnx` | [TEN VAD](https://github.com/TEN-framework/ten-vad/blob/main/LICENSE), distributed through sherpa-onnx release assets | Modified Apache-2.0 | Conditionally allowed | Conditionally allowed. The license includes additional deployment restrictions related to competing with Agora offerings. Demo use is lower risk, but customer-shipped device images should get legal confirmation. |
| ASR | `SenseVoiceSmall` / `sherpa-onnx-sense-voice-zh-en-ja-ko-yue-2024-07-17` | [FunASR model license](https://github.com/modelscope/FunASR/blob/main/MODEL_LICENSE), used through sherpa-onnx conversion | FunASR Model Open Source License v1.1 | Needs caution | The license allows use, copy, modification, and sharing with attribution, but it is not MIT or Apache. Because some wording is more limited than permissive OSS licenses, legal confirmation is recommended before bundling into a customer-shipped image. |
| Local LLM | `Qwen/Qwen3.5-4B` | [Qwen on Hugging Face](https://huggingface.co/Qwen/Qwen3.5-4B) | Apache-2.0 | Generally allowed | Generally allowed if Apache-2.0 license and notice are preserved. Re-check if the final demo uses a different Qwen variant. |
| LLM serving | `vLLM` | [vLLM project](https://github.com/vllm-project/vllm) | Apache-2.0 | Generally allowed | Generally allowed if Apache-2.0 license and notice are preserved. |

## Suggested Reply

We checked the planned local speech components. The speaker separation part is
anonymous speaker diarization within one meeting, not enrolled voiceprint
identification of known persons. The current diarization stack uses pyannote
segmentation under MIT and 3D-Speaker/ERes2Net under Apache-2.0 via
sherpa-onnx. These licenses are generally compatible with commercial demo usage
and redistribution, provided license notices and attribution are preserved.

For the broader meeting-minutes demo, SenseVoiceSmall and TEN VAD need extra
attention. SenseVoiceSmall uses the FunASR model license rather than MIT or
Apache, and TEN VAD uses a modified Apache-2.0 license with additional
deployment conditions. We can use them for demo evaluation with proper
attribution, but before bundling them into a customer-shipped device image, we
should keep exact model revisions, include all license notices, and get legal
confirmation.

## Compliance Notes

- Do not describe the feature as identifying a real person by voiceprint. Use
  "speaker diarization", "speaker separation", or "anonymous speaker labels".
- Do not save cross-meeting voice embeddings or use them to recognize fixed
  individuals unless a separate biometric and privacy review is completed.
- If a demo image is handed to a customer, include a `THIRD_PARTY_NOTICES` file
  covering model name, source URL, version or revision, license, and whether the
  model was converted or modified.
- The clearer items are pyannote segmentation, 3D-Speaker, sherpa-onnx,
  Qwen3.5-4B, and vLLM.
- The items that need extra legal review before customer distribution are
  SenseVoiceSmall and TEN VAD.

