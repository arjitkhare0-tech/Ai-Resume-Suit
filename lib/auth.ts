import jwt from "jsonwebtoken"
import { type NextRequest, type NextResponse } from "next/server"

const AUTH_COOKIE = "auth_token"
const TOKEN_MAX_AGE = 60 * 60 * 24 * 7 // 7 days

function getJwtSecret(): string {
  const secret = process.env.JWT_SECRET || process.env.AUTH_SECRET
  if (!secret) {
    if (process.env.NODE_ENV === "production") {
      throw new Error("JWT_SECRET (or AUTH_SECRET) must be set in production")
    }
    return "dev-only-change-me-in-production"
  }
  return secret
}

export type AuthUser = {
  userId: string
  email: string
  name?: string
}

export function createAuthToken(user: AuthUser): string {
  return jwt.sign(
    { userId: user.userId, email: user.email, name: user.name },
    getJwtSecret(),
    { expiresIn: TOKEN_MAX_AGE },
  )
}

export function getUserFromRequest(req: NextRequest): AuthUser | null {
  const token = req.cookies.get(AUTH_COOKIE)?.value
  if (!token) return null

  try {
    const payload = jwt.verify(token, getJwtSecret()) as {
      userId?: string
      email?: string
      name?: string
    }
    if (!payload.userId || !payload.email) return null
    return {
      userId: payload.userId,
      email: payload.email,
      name: payload.name,
    }
  } catch {
    return null
  }
}

export function setAuthCookie(res: NextResponse, token: string): void {
  res.cookies.set(AUTH_COOKIE, token, {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: TOKEN_MAX_AGE,
  })
}

export function clearAuthCookie(res: NextResponse): void {
  res.cookies.set(AUTH_COOKIE, "", {
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/",
    maxAge: 0,
  })
}
