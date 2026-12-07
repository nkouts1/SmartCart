"""Create first synthetic catalog schema. Price history is append-only."""

import sqlalchemy as sa
from alembic import op

revision = "0001_catalog"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "products",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("sku", sa.String(80), nullable=False, unique=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("brand", sa.String(100), nullable=False),
        sa.Column("category", sa.String(80), nullable=False),
        sa.Column("quantity", sa.Numeric(10, 3), nullable=False),
        sa.Column("unit", sa.String(12), nullable=False),
        sa.Column("search_text", sa.String(400), nullable=False),
        sa.CheckConstraint("quantity > 0", name="product_quantity_positive"),
    )
    op.create_index("ix_products_category", "products", ["category"])
    op.create_table(
        "retailers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(80), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
    )
    op.create_table(
        "data_sources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(80), nullable=False, unique=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("data_kind", sa.String(20), nullable=False),
        sa.Column("license", sa.String(120), nullable=False),
        sa.CheckConstraint("data_kind = 'synthetic'", name="source_synthetic_only"),
    )
    op.create_table(
        "price_observations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "product_id",
            sa.Integer(),
            sa.ForeignKey("products.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "retailer_id",
            sa.Integer(),
            sa.ForeignKey("retailers.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "source_id",
            sa.Integer(),
            sa.ForeignKey("data_sources.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("external_id", sa.String(120), nullable=False),
        sa.Column("price_cents", sa.Integer(), nullable=False),
        sa.Column("observed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("sales_channel", sa.String(30), nullable=False),
        sa.CheckConstraint("price_cents > 0", name="price_positive"),
        sa.CheckConstraint(
            "sales_channel IN ('physical_store', 'eshop', 'click_collect', 'marketplace')",
            name="valid_sales_channel",
        ),
        sa.UniqueConstraint(
            "source_id", "external_id", name="uq_source_external_observation"
        ),
    )
    op.create_index(
        "ix_price_product_retailer_time",
        "price_observations",
        ["product_id", "retailer_id", "observed_at"],
    )
    op.execute(
        "CREATE FUNCTION reject_price_mutation() RETURNS trigger LANGUAGE plpgsql AS $$ BEGIN RAISE EXCEPTION 'Price observations are append-only'; END; $$"
    )
    op.execute(
        "CREATE TRIGGER price_observations_append_only BEFORE UPDATE OR DELETE ON price_observations FOR EACH ROW EXECUTE FUNCTION reject_price_mutation()"
    )


def downgrade():
    op.drop_table("price_observations")
    op.execute("DROP FUNCTION reject_price_mutation()")
    op.drop_table("data_sources")
    op.drop_table("retailers")
    op.drop_index("ix_products_category", table_name="products")
    op.drop_table("products")
