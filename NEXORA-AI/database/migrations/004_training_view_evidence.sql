-- Expose the exact eligibility evidence needed by the local trainer.
-- The view still filters out unreviewed, unlicensed, privacy-unreviewed, and withdrawn samples.

CREATE OR REPLACE VIEW nexora_approved_training_examples AS
SELECT id, task_type, language, instruction, input_text, ideal_output, source_id, split,
       license_reviewed, privacy_reviewed, consent_status
FROM nexora_training_examples
WHERE review_status = 'approved'
  AND license_reviewed = TRUE
  AND privacy_reviewed = TRUE
  AND consent_status IN ('not_required','granted')
  AND split IN ('train','validation','test');
