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

// ===== Lawyer Auth Routes =====

// Register new lawyer
app.post("/make-server-2bf14967/lawyer/auth/register", async (c) => {
  try {
    const { name, email, password, lawFirm, licenseNumber, specialties, phone } = await c.req.json();

    if (!name || !email || !password || !lawFirm || !licenseNumber || !phone) {
      return c.json({ error: "所有必填字段都需要填写" }, 400);
    }

    if (password.length < 6) {
      return c.json({ error: "密码至少需要6位" }, 400);
    }

    if (!specialties || specialties.length === 0) {
      return c.json({ error: "请至少选择一个专业领域" }, 400);
    }

    const supabase = getSupabaseAdmin();

    // Create user with Supabase Auth
    const { data, error } = await supabase.auth.admin.createUser({
      email,
      password,
      user_metadata: { 
        name,
        role: 'lawyer',
        lawFirm,
        licenseNumber,
        specialties,
        phone,
        verified: false, // Lawyers need manual verification
      },
      email_confirm: true,
    });

    if (error) {
      console.error("Lawyer registration error:", error);
      if (error.message.includes('already registered')) {
        return c.json({ error: "该邮箱已被注册" }, 400);
      }
      return c.json({ error: error.message }, 400);
    }

    // Store additional lawyer data in KV
    const lawyerData = {
      id: data.user.id,
      email: data.user.email,
      name,
      lawFirm,
      licenseNumber,
      specialties,
      phone,
      verified: false,
      createdAt: data.user.created_at,
      rating: 0,
      reviewCount: 0,
      caseCount: 0,
    };

    await kv.set(`lawyer:${data.user.id}`, lawyerData);

    return c.json({
      lawyer: lawyerData,
    });
  } catch (error) {
    console.error("Lawyer registration error:", error);
    return c.json({ error: "注册失败，请稍后重试" }, 500);
  }
});

// Login lawyer
app.post("/make-server-2bf14967/lawyer/auth/login", async (c) => {
  try {
    const { email, password } = await c.req.json();

    if (!email || !password) {
      return c.json({ error: "邮箱和密码不能为空" }, 400);
    }

    const supabase = getSupabaseClient();

    // Sign in with email and password
    const { data, error } = await supabase.auth.signInWithPassword({
      email,
      password,
    });

    if (error) {
      console.error("Lawyer login error:", error);
      if (error.message.includes('Invalid')) {
        return c.json({ error: "邮箱或密码错误" }, 401);
      }
      return c.json({ error: error.message }, 400);
    }

    // Check if user is a lawyer
    if (data.user.user_metadata.role !== 'lawyer') {
      return c.json({ error: "此账号不是律师账号，请使用用户登录入口" }, 403);
    }

    // Get lawyer data from KV
    const lawyerData = await kv.get(`lawyer:${data.user.id}`);

    if (!lawyerData) {
      return c.json({ error: "律师数据未找到" }, 404);
    }

    return c.json({
      lawyer: lawyerData,
      session: {
        access_token: data.session.access_token,
        refresh_token: data.session.refresh_token,
      },
    });
  } catch (error) {
    console.error("Lawyer login error:", error);
    return c.json({ error: "登录失败，请稍后重试" }, 500);
  }
});

// Get current lawyer from token
app.get("/make-server-2bf14967/lawyer/auth/me", async (c) => {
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

    // Check if user is a lawyer
    if (user.user_metadata.role !== 'lawyer') {
      return c.json({ error: "此账号不是律师账号" }, 403);
    }

    // Get lawyer data from KV
    const lawyerData = await kv.get(`lawyer:${user.id}`);

    if (!lawyerData) {
      return c.json({ error: "律师数据未找到" }, 404);
    }

    return c.json({
      lawyer: lawyerData,
    });
  } catch (error) {
    console.error("Get lawyer error:", error);
    return c.json({ error: "获取律师信息失败" }, 500);
  }
});

// Update lawyer profile
app.put("/make-server-2bf14967/lawyer/profile", async (c) => {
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

    if (user.user_metadata.role !== 'lawyer') {
      return c.json({ error: "此账号不是律师账号" }, 403);
    }

    const updateData = await c.req.json();
    const lawyerData = await kv.get(`lawyer:${user.id}`);

    if (!lawyerData) {
      return c.json({ error: "律师数据未找到" }, 404);
    }

    const updatedLawyer = {
      ...lawyerData,
      ...updateData,
      id: user.id, // Ensure ID cannot be changed
      email: user.email, // Ensure email cannot be changed
      updatedAt: new Date().toISOString(),
    };

    await kv.set(`lawyer:${user.id}`, updatedLawyer);

    return c.json({ lawyer: updatedLawyer });
  } catch (error) {
    console.error("Update lawyer profile error:", error);
    return c.json({ error: "更新律师信息失败" }, 500);
  }
});

// Get all verified lawyers (for user to browse)
app.get("/make-server-2bf14967/lawyers", async (c) => {
  try {
    const specialty = c.req.query('specialty');
    const prefix = 'lawyer:';
    const allLawyers = await kv.getByPrefix(prefix);

    // Filter verified lawyers
    let lawyers = allLawyers.filter((lawyer: any) => lawyer.verified);

    // Filter by specialty if provided
    if (specialty) {
      lawyers = lawyers.filter((lawyer: any) => 
        lawyer.specialties.includes(specialty)
      );
    }

    // Sort by rating
    lawyers.sort((a: any, b: any) => b.rating - a.rating);

    return c.json({ lawyers });
  } catch (error) {
    console.error("Get lawyers error:", error);
    return c.json({ error: "获取律师列表失败" }, 500);
  }
});

Deno.serve(app.fetch);