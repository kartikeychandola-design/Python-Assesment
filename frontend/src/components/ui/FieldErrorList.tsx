import type { ApiFieldError } from '../../types/api-error'

interface FieldErrorListProps {
  fields?: ApiFieldError[]
}

export function FieldErrorList({ fields }: FieldErrorListProps) {
  if (!fields?.length) {
    return null
  }

  return (
    <ul className="field-error-list">
      {fields.map((fieldError) => (
        <li key={`${fieldError.field}-${fieldError.message}`}>
          <strong>{fieldError.field}</strong>: {fieldError.message}
        </li>
      ))}
    </ul>
  )
}
