import { Hono } from "npm:hono";
import { cors } from "npm:hono/cors";
import { logger } from "npm:hono/logger";
import * as kv from "./kv_store.tsx";
import { createClient } from "npm:@supabase/supabase-js@2";

const app = new Hono();

// Create Supabase clients
const getSupabaseAdmin = () => {
  return createClient(
    Deno.env.get('SUPABASE_URL') ?? '',
    Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') ?? '',
  );
};

const getSupabaseClient = () => {
  return createClient(
    Deno.env.get('SUPABASE_URL') ?? '',
    Deno.env.get('SUPABASE_ANON_KEY') ?? '',
  );
};

// Enable logger
app.use('*', logger(console.log));

// Enable CORS for all routes and methods
app.use(
  "/*",
  cors({
    origin: "*",
    allowHeaders: ["Content-Type", "Authorization"],
    allowMethods: ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    exposeHeaders: ["Content-Length"],
    maxAge: 600,
  }),
);

// Health check endpoint
app.get("/make-server-2bf14967/health", (c) => {
  return c.json({ status: "ok" });
});

// ===== Auth Routes =====

// Register new user
app.post("/make-server-2bf14967/auth/register", async (c) => {
  try {
    const { name, email, password } = await c.req.json();

    if (!name || !email || !password) {
      return c.json({ error: "Name, email and password are required" }, 400);
    }

    if (password.length < 6) {
      return c.json({ error: "Password must be at least 6 characters" }, 400);
    }

    const supabase = getSupabaseAdmin();

    // Create user with Supabase Auth
    const { data, error } = await supabase.auth.admin.createUser({
      email,
      password,
      user_metadata: { name },
      // Automatically confirm the user's email since an email server hasn't been configured.
      email_confirm: true,
    });

    if (error) {
      console.error("Registration error:", error);
      if (error.message.includes('already registered')) {
        return c.json({ error: "该邮箱已被注册" }, 400);
      }
      return c.json({ error: error.message }, 400);
    }

    return c.json({
      user: {
        id: data.user.id,
        email: data.user.email,
        name: data.user.user_metadata.name,
        createdAt: data.user.created_at,
      },
    });
  } catch (error) {
    console.error("Registration error:", error);
    return c.json({ error: "注册失败，请稍后重试" }, 500);
  }
});

// Login user
app.post("/make-server-2bf14967/auth/login", async (c) => {
  try {
    const { email, password } = await c.req.json();

    if (!email || !password) {
      return c.json({ error: "Email and password are required" }, 400);
    }

    const supabase = getSupabaseClient();

    // Sign in with email and password
    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password,
    });

    if (error) {
      console.error("Login error:", error);
      if (error.message.includes('Invalid')) {
        return c.json({ error: "邮箱或密码错误" }, 401);
      }
      return c.json({ error: error.message }, 400);
    }

    return c.json({
      user: {
        id: data.user.id,
        email: data.user.email,
        name: data.user.user_metadata.name,
        createdAt: data.user.created_at,
      },
      session: {
        access_token: data.session.access_token,
        refresh_token: data.session.refresh_token,
      },
    });
  } catch (error) {
    console.error("Login error:", error);
    return c.json({ error: "登录失败，请稍后重试" }, 500);
  }
});

// Get current user from token
app.get("/make-server-2bf14967/auth/me", async (c) => {
  try {
    const accessToken = c.req.header('Authorization')?.split(' ')[1];
    
    if (!accessToken) {
      return c.json({ error: "未授权" }, 401);
    }

    const supabase = getSupabaseAdmin();
    const { data: { user }, error } = await supabase.auth.getUser(accessToken);

    if (error || !user) {
      return c.json({ error: "未授权" }, 401);
    }

    return c.json({
      user: {
        id: user.id,
        email: user.email,
        name: user.user_metadata.name,
        createdAt: user.created_at,
      },
    });
  } catch (error) {
    console.error("Get user error:", error);
    return c.json({ error: "获取用户信息失败" }, 500);
  }
});

// ===== Cases Routes =====

// Save or update a case
app.post("/make-server-2bf14967/cases", async (c) => {
  try {
    const accessToken = c.req.header('Authorization')?.split(' ')[1];
    
    if (!accessToken) {
      return c.json({ error: "未授权" }, 401);
    }

    const supabase = getSupabaseAdmin();
    const { data: { user }, error: authError } = await supabase.auth.getUser(accessToken);

    if (authError || !user) {
      return c.json({ error: "未授权" }, 401);
    }

    const caseData = await c.req.json();
    const caseId = caseData.id || crypto.randomUUID();
    const key = `case:${user.id}:${caseId}`;

    const caseToSave = {
      ...caseData,
      id: caseId,
      userId: user.id,
      updatedAt: new Date().toISOString(),
    };

    await kv.set(key, caseToSave);

    return c.json({ id: caseId, success: true });
  } catch (error) {
    console.error("Save case error:", error);
    return c.json({ error: "保存案件失败" }, 500);
  }
});

// Get all cases for a user
app.get("/make-server-2bf14967/cases", async (c) => {
  try {
    const accessToken = c.req.header('Authorization')?.split(' ')[1];
    
    if (!accessToken) {
      return c.json({ error: "未授权" }, 401);
    }

    const supabase = getSupabaseAdmin();
    const { data: { user }, error: authError } = await supabase.auth.getUser(accessToken);

    if (authError || !user) {
      return c.json({ error: "未授权" }, 401);
    }

    const prefix = `case:${user.id}:`;
    const cases = await kv.getByPrefix(prefix);

    // Sort by updatedAt descending
    cases.sort((a: any, b: any) => 
      new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime()
    );

    return c.json({ cases });
  } catch (error) {
    console.error("Get cases error:", error);
    return c.json({ error: "获取案件列表失败" }, 500);
  }
});

// Delete a case
app.delete("/make-server-2bf14967/cases/:caseId", async (c) => {
  try {
    const accessToken = c.req.header('Authorization')?.split(' ')[1];
    
    if (!accessToken) {
      return c.json({ error: "未授权" }, 401);
    }

    const supabase = getSupabaseAdmin();
    const { data: { user }, error: authError } = await supabase.auth.getUser(accessToken);

    if (authError || !user) {
      return c.json({ error: "未授权" }, 401);
    }

    const caseId = c.req.param('caseId');
    const key = `case:${user.id}:${caseId}`;

    await kv.del(key);

    return c.json({ success: true });
  } catch (error) {
    console.error("Delete case error:", error);
    return c.json({ error: "删除案件失败" }, 500);
  }
});

Deno.serve(app.fetch);