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
    const { name, email, password, inviteCode } = await c.req.json();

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
      user_metadata: { 
        name,
        role: 'user',
      },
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

    // Create user profile with initial credits (100 credits for new user)
    const userProfile = {
      id: data.user.id,
      email: data.user.email,
      name,
      credits: 100, // New user bonus
      inviteCode: generateInviteCode(data.user.id),
      invitedBy: inviteCode || null,
      createdAt: data.user.created_at,
    };

    await kv.set(`user:${data.user.id}`, userProfile);

    // Record credit transaction
    await recordCreditTransaction({
      userId: data.user.id,
      userType: 'user',
      amount: 100,
      type: 'bonus',
      description: '新用户注册奖励',
      relatedId: null,
    });

    // If user was invited, give bonus to inviter
    if (inviteCode) {
      const inviter = await getUserByInviteCode(inviteCode);
      if (inviter) {
        await addCredits(inviter.id, inviter.role || 'user', 50, 'invite', '邀请新用户奖励');
      }
    }

    return c.json({
      user: {
        id: data.user.id,
        email: data.user.email,
        name: data.user.user_metadata.name,
        credits: 100,
        inviteCode: userProfile.inviteCode,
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

    // Get user profile from KV
    const userProfile = await kv.get(`user:${data.user.id}`);

    return c.json({
      user: {
        id: data.user.id,
        email: data.user.email,
        name: data.user.user_metadata.name,
        credits: userProfile?.credits || 0,
        inviteCode: userProfile?.inviteCode || '',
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
    const { name, email, password, lawFirm, licenseNumber, specialties, phone, inviteCode } = await c.req.json();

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

    // Store additional lawyer data in KV with initial credits (1000 for new lawyer)
    const lawyerData = {
      id: data.user.id,
      email: data.user.email,
      name,
      lawFirm,
      licenseNumber,
      specialties,
      phone,
      verified: false,
      credits: 1000, // New lawyer bonus
      inviteCode: generateInviteCode(data.user.id),
      invitedBy: inviteCode || null,
      createdAt: data.user.created_at,
      rating: 0,
      reviewCount: 0,
      caseCount: 0,
    };

    await kv.set(`lawyer:${data.user.id}`, lawyerData);

    // Record credit transaction
    await recordCreditTransaction({
      userId: data.user.id,
      userType: 'lawyer',
      amount: 1000,
      type: 'bonus',
      description: '新律师注册奖励',
      relatedId: null,
    });

    // If lawyer was invited, give bonus to inviter
    if (inviteCode) {
      const inviter = await getUserByInviteCode(inviteCode);
      if (inviter) {
        const bonusAmount = inviter.role === 'lawyer' ? 200 : 200;
        await addCredits(inviter.id, inviter.role || 'user', bonusAmount, 'invite', '邀请新律师奖励');
      }
    }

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

// ===== Credits Routes =====

// Get credit history
app.get("/make-server-2bf14967/credits/history", async (c) => {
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

    const prefix = `credit_transaction:${user.id}:`;
    const transactions = await kv.getByPrefix(prefix);

    // Sort by createdAt descending
    transactions.sort((a: any, b: any) => 
      new Date(b.createdAt || 0).getTime() - new Date(a.createdAt || 0).getTime()
    );

    return c.json({ transactions });
  } catch (error) {
    console.error("Get credit history error:", error);
    return c.json({ error: "获取积分历史失败" }, 500);
  }
});

// Daily check-in
app.post("/make-server-2bf14967/credits/checkin", async (c) => {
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

    const userType = user.user_metadata.role === 'lawyer' ? 'lawyer' : 'user';
    const userKey = `${userType}:${user.id}`;
    const userData = await kv.get(userKey);

    if (!userData) {
      return c.json({ error: "用户数据未找到" }, 404);
    }

    // Check if already checked in today
    const today = new Date().toDateString();
    const lastCheckin = userData.lastCheckin ? new Date(userData.lastCheckin).toDateString() : null;

    if (lastCheckin === today) {
      return c.json({ error: "今天已经打卡过了" }, 400);
    }

    // Add 10 credits
    const newCredits = (userData.credits || 0) + 10;
    await kv.set(userKey, { ...userData, credits: newCredits, lastCheckin: new Date().toISOString() });

    // Record transaction
    await recordCreditTransaction({
      userId: user.id,
      userType,
      amount: 10,
      type: 'bonus',
      description: '每日打卡奖励',
      relatedId: null,
    });

    return c.json({ credits: newCredits, success: true });
  } catch (error) {
    console.error("Check-in error:", error);
    return c.json({ error: "打卡失败，请稍后重试" }, 500);
  }
});

// Get user/lawyer credits balance
app.get("/make-server-2bf14967/credits/balance", async (c) => {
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

    const userType = user.user_metadata.role === 'lawyer' ? 'lawyer' : 'user';
    const userKey = `${userType}:${user.id}`;
    const userData = await kv.get(userKey);

    if (!userData) {
      return c.json({ error: "用户数据未找到" }, 404);
    }

    return c.json({ 
      credits: userData.credits || 0,
      inviteCode: userData.inviteCode || '',
    });
  } catch (error) {
    console.error("Get balance error:", error);
    return c.json({ error: "获取积分余额失败" }, 500);
  }
});

// Helper functions
function generateInviteCode(userId: string): string {
  const prefix = 'INV';
  const timestamp = Date.now().toString(36);
  const randomPart = Math.random().toString(36).substring(2, 8);
  return `${prefix}-${userId.substring(0, 4)}-${timestamp}-${randomPart}`;
}

async function recordCreditTransaction(transaction: {
  userId: string;
  userType: 'user' | 'lawyer';
  amount: number;
  type: 'bonus' | 'invite' | 'purchase' | 'refund' | 'consume' | 'earn';
  description: string;
  relatedId: string | null;
}): Promise<void> {
  const key = `credit_transaction:${transaction.userId}:${crypto.randomUUID()}`;
  const transactionWithTimestamp = {
    ...transaction,
    createdAt: new Date().toISOString(),
  };
  await kv.set(key, transactionWithTimestamp);
}

async function getUserByInviteCode(inviteCode: string): Promise<any | null> {
  const userPrefix = 'user:';
  const lawyerPrefix = 'lawyer:';
  const allUsers = await kv.getByPrefix(userPrefix);
  const allLawyers = await kv.getByPrefix(lawyerPrefix);
  
  const user = allUsers.find((u: any) => u.inviteCode === inviteCode);
  if (user) return { ...user, role: 'user' };
  
  const lawyer = allLawyers.find((l: any) => l.inviteCode === inviteCode);
  if (lawyer) return { ...lawyer, role: 'lawyer' };
  
  return null;
}

async function addCredits(userId: string, userType: 'user' | 'lawyer', amount: number, type: 'bonus' | 'invite' | 'purchase' | 'refund' | 'consume' | 'earn', description: string): Promise<void> {
  const userKey = `${userType}:${userId}`;
  const user = await kv.get(userKey);

  if (!user) {
    console.error(`User ${userId} not found`);
    return;
  }

  const newCredits = (user.credits || 0) + amount;
  await kv.set(userKey, { ...user, credits: newCredits });

  await recordCreditTransaction({
    userId,
    userType,
    amount,
    type,
    description,
    relatedId: null,
  });
}

Deno.serve(app.fetch);