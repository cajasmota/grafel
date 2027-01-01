import java.sql.Connection;
import jakarta.persistence.EntityManager;
import jakarta.persistence.Query;

public class BranchDao {
    void ifElse(Connection c, boolean flag) {
        String sql;
        if (flag) {
            sql = "select * from only_a";
        } else {
            sql = "select * from only_b";
        }
        c.prepareStatement(sql);
    }

    void ifAlone(Connection c, boolean flag) {
        String sql = "select * from only_base";
        if (flag) {
            sql = "select * from only_branch";
        }
        c.prepareStatement(sql);
    }

    void switchCase(Connection c, int kind) {
        String sql;
        switch (kind) {
            case 1:
                sql = "select * from only_switch_a";
                break;
            default:
                sql = "select * from only_switch_b";
                break;
        }
        c.prepareStatement(sql);
    }

    void switchExpression(Connection c, int kind) {
        String sql = switch (kind) {
            case 1 -> "select * from only_expr_a";
            default -> "select * from only_expr_b";
        };
        c.prepareStatement(sql);
    }

    void ternary(Connection c, boolean flag) {
        String sql = flag ? "select * from only_then" : "select * from only_else";
        c.prepareStatement(sql);
    }

    void appendInBranch(Connection c, boolean flag) {
        String sql = "select * from only_append";
        if (flag) {
            sql += " where active = 1";
        }
        c.prepareStatement(sql);
    }

    void oneLiteralBranch(Connection c, boolean flag, String other) {
        String sql;
        if (flag) {
            sql = "select * from only_literal";
        } else {
            sql = other;
        }
        c.prepareStatement(sql);
    }

    void tooMany(Connection c, int kind) {
        String sql;
        switch (kind) {
            case 1: sql = "select * from many_one"; break;
            case 2: sql = "select * from many_two"; break;
            case 3: sql = "select * from many_three"; break;
            case 4: sql = "select * from many_four"; break;
            case 5: sql = "select * from many_five"; break;
            case 6: sql = "select * from many_six"; break;
            case 7: sql = "select * from many_seven"; break;
            case 8: sql = "select * from many_eight"; break;
            case 9: sql = "select * from many_nine"; break;
            default: sql = "select * from many_default"; break;
        }
        c.prepareStatement(sql);
    }

    void switchFallThrough(Connection c, int kind) {
        String sql;
        switch (kind) {
            case 1:
                sql = "select * from only_fall_a";
            case 2:
                sql = "select * from only_fall_b";
                break;
            default:
                sql = "select * from only_fall_default";
                break;
        }
        c.prepareStatement(sql);
    }

    void switchDefaultText(Connection c, String kind) {
        String sql = "select * from only_text_base";
        switch (kind) {
            case "default":
                sql = "select * from only_text_case";
                break;
        }
        c.prepareStatement(sql);
    }

    void switchYieldBlock(Connection c, int kind) {
        String sql = switch (kind) {
            case 1 -> {
                String picked = "select * from only_yield_a";
                yield picked;
            }
            default -> {
                String picked = "select * from only_yield_b";
                yield picked;
            }
        };
        c.prepareStatement(sql);
    }

    private static final String FIELD_TERNARY_SQL =
        true ? "select * from only_field_then" : "select * from only_field_else";

    void callInsideBranch(Connection c, boolean flag) {
        String sql = "select * from only_inside_base";
        if (flag) {
            sql = "select * from only_inside_then";
        } else {
            sql = "select * from only_inside_else";
            c.prepareStatement(sql);
        }
    }

    void switchBracedCase(Connection c, int kind) {
        String sql = "select * from only_braced_initial";
        switch (kind) {
            case 1: {
                sql = "select * from only_braced_a";
                break;
            }
            default: {
                sql = "select * from only_braced_b";
                break;
            }
        }
        c.prepareStatement(sql);
    }

    void ternaryArgument(Connection c, boolean flag) {
        String ignored = "select * from only_arg_ignored";
        c.prepareStatement(flag ? "select * from only_arg_then" : "select * from only_arg_else");
    }

    void ternaryConcat(Connection c, boolean flag) {
        c.prepareStatement("select * from " + (flag ? "only_cat_then" : "only_cat_else"));
    }

    void finalFieldTernary(Connection c) {
        c.prepareStatement(FIELD_TERNARY_SQL);
    }

    void switchArgument(Connection c, int kind) {
        c.prepareStatement(switch (kind) {
            case 1 -> "select * from only_switch_arg_a";
            default -> "select * from only_switch_arg_b";
        });
    }

    void helperAppend(EntityManager em, boolean withOwner, boolean withTag) {
        em.createNativeQuery(buildCount(withOwner, withTag));
    }

    private String buildCount(boolean withOwner, boolean withTag) {
        String s = "select count(*) from parts p inner join stores t on p.store_id = t.id ";
        if (withOwner) { s += " inner join owners o on p.owner_id = o.id "; }
        if (withTag) { s += " inner join tags g on p.id = g.part_id "; } else { s += " left join marks m on p.id = m.part_id "; }
        s += buildWhere(withOwner);
        return s;
    }

    private String buildWhere(boolean withOwner) {
        if (withOwner) { return " where o.active = 1"; }
        return "";
    }

    Query joinedHelpers(EntityManager em, boolean all) {
        String f = joinSelect(all) + joinFrom(all) + " order by a.id";
        return em.createNativeQuery(f);
    }

    private String joinSelect(boolean all) {
        String s = "select a.id from activities a";
        if (all) { s += " inner join contacts c on a.cid = c.id"; }
        return s;
    }

    private String joinFrom(boolean all) {
        String f = " inner join teams t on a.tid = t.id";
        if (all) { f += " left join employee_info e on e.cid = c.id"; }
        return f;
    }

    Query emptyJoined(EntityManager em, boolean a, boolean b) {
        String join = "";
        if (a) {
            if (b) {
                join += " left join ( select lic.id from licences lic ) ";
            }
        }
        String sql = "select v.id from people v " + join + " order by v.id";
        return em.createNativeQuery(sql);
    }

    Query builderSwitch(EntityManager em, int kind) {
        StringBuilder query = new StringBuilder();
        query.append("select p.id from products p ");
        switch (kind) {
            case 1:
                query.append(" inner join stocks s on p.id = s.pid ");
                break;
            default:
                query.append(" left join warehouses w on p.wid = w.id ");
                break;
        }
        query.append(" where p.active = true");
        return em.createNativeQuery(query.toString());
    }

    void earlyReturn(Connection c, boolean flag) {
        String sql = "select * from ret_base";
        if (flag) {
            sql = "select * from ret_a";
            return;
        }
        c.prepareStatement(sql);
    }

    void earlyThrow(Connection c, boolean flag) {
        String sql = "select * from throw_base";
        if (flag) {
            sql = "select * from throw_a";
            throw new IllegalStateException();
        }
        c.prepareStatement(sql);
    }
}
