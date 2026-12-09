import { cn } from "@/lib/utils"

const MIN_PASSWORD_LENGTH = 8
const MAX_PASSWORD_LENGTH = 128

type PasswordStrength = {
  label: string
  score: number
  color: string
}

function getPasswordStrength(password: string): PasswordStrength {
  if (password.length < MIN_PASSWORD_LENGTH) {
    return { label: "Too short", score: 1, color: "bg-destructive" }
  }

  if (password.length > MAX_PASSWORD_LENGTH) {
    return { label: "Too long", score: 1, color: "bg-destructive" }
  }

  const score = [
    password.length >= 12,
    /[a-z]/.test(password) && /[A-Z]/.test(password),
    /\d/.test(password),
    /[^a-zA-Z0-9]/.test(password),
  ].filter(Boolean).length

  if (score === 0) {
    return { label: "Weak", score: 1, color: "bg-destructive" }
  }
  if (score === 1) {
    return { label: "Fair", score: 2, color: "bg-yellow-500" }
  }
  if (score === 2) {
    return { label: "Good", score: 3, color: "bg-blue-500" }
  }
  return { label: "Strong", score: 4, color: "bg-green-600" }
}

function PasswordStrengthIndicator({ password }: { password: string }) {
  if (!password) return null

  const strength = getPasswordStrength(password)

  return (
    <div className="space-y-1" data-testid="password-strength">
      <div
        className="flex gap-1"
        role="meter"
        aria-label={`Password strength: ${strength.label}`}
        aria-valuemin={1}
        aria-valuemax={4}
        aria-valuenow={strength.score}
      >
        {Array.from({ length: 4 }, (_, index) => (
          <div
            key={index}
            className={cn(
              "h-1.5 flex-1 rounded-full bg-muted",
              index < strength.score && strength.color,
            )}
          />
        ))}
      </div>
      <p className="text-muted-foreground text-xs" aria-live="polite">
        {strength.label}
        {strength.label === "Too short" && " — use at least 8 characters"}
        {strength.label === "Too long" && " — use no more than 128 characters"}
      </p>
    </div>
  )
}

export { PasswordStrengthIndicator }
