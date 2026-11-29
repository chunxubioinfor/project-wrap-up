import pvlib

LYNGBY = dict(latitude=55.79, longitude=12.52)


def apply_filters(df, cfg):
    loc = pvlib.location.Location(**LYNGBY, tz=df.index.tz)
    cs = loc.get_clearsky(df.index)["ghi"]
    keep = (df.poa_wm2 >= cfg["min_poa_wm2"]) & (df.poa_wm2 / cs.clip(lower=1) >= cfg["clear_sky_ratio"])
    keep &= df.t_mod_c <= cfg["max_t_mod_c"]
    if cfg.get("exclude_clipping"):
        keep &= df.p_ac_kw < 0.98 * df.p_ac_kw.quantile(0.999)
    return df[keep]
